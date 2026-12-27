"""Validate the service with its expected executable in a disposable home."""

import os
import shutil
import subprocess
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
    home = Path(tmp)
    dest = home / ".local/lib/surface-tablet"
    dest.mkdir(parents=True)
    shutil.copy2(root / "tablet/surface-tablet", dest)
    subprocess.run(
        ["systemd-analyze", "--user", "verify", root / "tablet/surface-tablet.service"],
        env=dict(os.environ, HOME=tmp),
        check=True,
    )
