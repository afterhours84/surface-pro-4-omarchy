"""Dry-run the Surface power rule against this machine's device tree."""

import json
import pathlib
import subprocess
import tempfile

rule = pathlib.Path(__file__).with_name("81-surface-pro4-ac.rules")
data = rule.read_text()
key = "SURFACE_PRO4_AC_ONLINE"
trigger = "udevadm trigger --action=change --subsystem-match=power_supply --sysname-match=ADP1"
with tempfile.TemporaryDirectory() as tmp:

    def test(contents, device="BAT1", action="change"):
        (pathlib.Path(tmp) / rule.name).write_text(contents)
        result = subprocess.check_output(
            [
                "udevadm",
                "test",
                "-a",
                action,
                "-D",
                tmp,
                "--json=short",
                "/sys/class/power_supply/" + device,
            ],
            stderr=subprocess.DEVNULL,
        )
        obj = json.loads(result)
        return trigger in str(obj.get("queuedCommands", [])), obj["properties"]

    assert not test(data, device="ADP1")[0]
    assert not test(data, action="add")[0]
    # Stub the previous state and current input for udev's test runner.
    for previous in ("", "0", "1"):
        for actual in ("0", "1"):
            example = data.replace(
                'IMPORT{db}="' + key + '"', "ENV{" + key + '}="' + previous + '"'
            )
            example = example.replace(
                "ATTR{[power_supply/ADP1]online}", "ENV{.TEST_ONLINE}"
            )
            example = 'ENV{.TEST_ONLINE}="' + actual + '"\n' + example
            queued, props = test(example)
            assert queued == (previous != actual), (previous, actual, queued)
            assert key + "=" + actual in props
    print(
        "Passed both charger states, duplicate suppression, first reading and event filtering."
    )
