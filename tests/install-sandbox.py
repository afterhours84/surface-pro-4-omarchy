"""Check the user installer with a temporary HOME and a recording systemctl."""

import os
import subprocess
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as temp:
    home = Path(temp)
    stub = home / "systemctl"
    stub.write_text('#!/usr/bin/bash\nprintf "%s\\n" "$*" >>"$HOME/systemd.actions"\n')
    stub.chmod(0o700)
    env = dict(os.environ, HOME=temp, PATH=temp + ":" + os.environ["PATH"])
    cmd = [root / "tablet/install-user"]
    subprocess.run(cmd, env=env, check=True)
    assert (home / ".local/bin/surface-tablet").is_symlink()
    assert (home / ".local/lib/surface-tablet/wvkbd-deskintl").is_file()
    assert len(list((home / ".local/share/applications").glob("*.desktop"))) == 4
    assert (
        "--user enable --now surface-tablet.service"
        in (home / "systemd.actions").read_text()
    )
    result = subprocess.run(cmd, env=env, capture_output=True, text=True)
    assert result.returncode != 0 and "Existing installation" in result.stderr
    print(
        "Test home installation, launcher validation and overwrite protection passed."
    )
