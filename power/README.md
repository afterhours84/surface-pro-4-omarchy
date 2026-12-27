# Surface Pro 4 shows charging after unplugging

On the affected machine, Linux reported `ADP1/online = 0` and `BAT1/status = Discharging`, while UPower still cached `Online = true` for the AC adapter. Omarchy showed a charging icon. A physical plug/unplug test generated BAT1 events but missed the matching ADP1 events. [A previous Surface Pro 4 report](https://github.com/jakeday/linux-surface/issues/223) describes the same symptom.

## Check before installing

From the repository root, run `./tools/check-surface` while plugged in. Repeat a few seconds after unplugging. On a working system, the two adapter readings agree.

| Charger | Kernel ADP1 | UPower ADP1 |
| --- | --- | --- |
| Connected | 1 | true |
| Disconnected | 0 | false |

If the kernel's AC reading itself is wrong, stop here. This rule depends on that reading. A full battery or a low-power charger can also leave a connected battery idle or discharging.

To watch the events during a physical test, run this and press Ctrl+C when finished.

```sh
udevadm monitor --kernel --udev --subsystem-match=power_supply
```

For a one-time refresh on this hardware, try the following. Check the indicator again before deciding whether to install the persistent rule.

```sh
sudo udevadm trigger --action=change --settle --subsystem-match=power_supply --sysname-match=ADP1
```

## Install the event rule

Requires systemd/udev, UPower, Bash and a Surface Pro 4 reporting `ADP1` and `BAT1`. The test uses Python 3 and a recent `udevadm test` with JSON and extra rule directories. Run these from the repository root. Read the rule and installer before granting administrator access.

```sh
cat power/81-surface-pro4-ac.rules power/install-rule
udevadm verify power/81-surface-pro4-ac.rules
python power/test-rule.py
sudo ./power/install-rule
```

The installer refuses an existing file, reloads udev and triggers one battery event. It checks that UPower agrees with Linux and rolls back on a failed verification. Unplug, wait a few seconds and check again, then reconnect. No reboot is required.

On a BAT1 change, the rule compares the actual adapter flag with the last value recorded in udev. It requests a fresh ADP1 event on the first reading and whenever the value changes. It ignores ADP1 events, so the rule cannot trigger itself. No polling daemon, firmware edits or charging limits are involved. If the hardware misses **both** events, the status may lag until another BAT1 change.

## Undo

After confirming the installed file matches this checkout, remove just this rule and reload udev.

```sh
rule=/etc/udev/rules.d/81-surface-pro4-ac.rules
cmp power/81-surface-pro4-ac.rules "$rule" && sudo unlink "$rule"
sudo udevadm control --reload
```
