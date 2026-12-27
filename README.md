# Surface Pro 4 on Omarchy Linux

Restore the **stereo microphone after suspend**, fix a charger icon stuck on **charging** after unplugging, and rotate the display and touch input together when the Type Cover comes off.

This is a collection of independent fixes and setup notes for the **Microsoft Surface Pro 4** running **Omarchy, Arch Linux and Hyprland**. Start with the symptom that matches your machine. The charger fix works independently of the tablet service.

## Find your symptom

| Symptom | First step |
| --- | --- |
| Built-in microphone has loud static on the left after sleep | [Check the Realtek ALC298 before and after suspend](microphone/README.md#check-the-hardware-first) |
| Battery icon says charging with the cable out | [Compare Linux and UPower, then install the ADP1 event rule](power/README.md) |
| Detaching the keyboard leaves the screen in landscape | [Set up Type Cover detection and autorotation](tablet/README.md) |
| Screen rotates but taps land in the wrong place | [Rotate the internal panel and IPTS devices together](tablet/README.md) |
| Tablet controls work only after a manual restart | [Wait for the Hyprland session at login](tablet/README.md#if-it-works-manually-but-skips-login) |
| Need a touch keyboard or landscape lock | [Build wvkbd and enable the right-edge controls](tablet/README.md) |
| Touch disappears after booting a different kernel | [Check the running kernel and iptsd](docs/hardware.md#touchscreen-and-pen) |
| No camera in Chrome, Chromium or PipeWire | [Set up the front and rear IPU3 cameras](docs/hardware.md#front-and-rear-cameras) |
| Two-finger scrolling feels backward | [Change touchpad direction in Hyprland Lua](docs/hardware.md#reverse-type-cover-scrolling) |
| Secure Boot loads an older kernel after an update | [Trace the firmware path and review the UKI signing and update examples](boot/README.md) |

## Start with a read-only check

From a terminal in your Hyprland desktop, run this in the downloaded or cloned repository.

```sh
./tools/check-surface
```

The report checks the hardware model, boot protections, charging state, Type Cover switch permissions, touch devices and rotation prerequisites. It makes no configuration changes. For a charging issue, run it twice with a few seconds between connecting or disconnecting the charger. The [power guide](power/README.md) explains which values should change.

For hands-on testing, download the repository and open [docs/checklist.html](docs/checklist.html) locally in your browser. The **31 checks** cover touch, cameras, sleep, input and accessories. The drawing pad counts simultaneous fingers and shows pen pressure when available. The page stores selections locally and sends no results anywhere.

## What was tested

One Surface Pro 4 running Omarchy 4.6.3, Hyprland 0.57.2 with Lua and UWSM, Linux Surface 7.3.10 and iptsd 3.1.2. The reference Type Cover switch was `045e:09c0`, the panel was `eDP-1`, and the power supplies were `BAT1` and `ADP1`.

| Feature | Evidence and limits |
| --- | --- |
| Stereo microphone | On one Surface Pro 4, left-channel static returned after s2idle. Restoring the ALC298 setting brought back both channels. After the automatic repair, quiet levels measured −74.42 and −74.72 dBFS. [Measurements and hardware limits](microphone/README.md#evidence) · [Driver report](microphone/DRIVER-REPORT.md) |
| Charger status | Reproduced stale AC status. Observed battery-only events, then verified the refreshed adapter reading while connected and after a real unplug. |
| Tablet mode | Tested physical rotation and return to typing. Automated tests cover orientation filtering, touch and stylus transforms, external displays and cover state changes. Physical pen pressure and all cover variants remain unverified. |
| Touch and cameras | Basic touch worked. Both visible-light cameras produced 720p frames. Infrared, call quality and 1080p are outside the verified results. |
| Boot and updates | Booted a locally signed UKI with Secure Boot, integrity lockdown and module signatures enforced. A scheduled update check succeeded. The next real kernel upgrade still needs testing. |

The instructions are scoped to that setup. Check device names, versions and switch capabilities before adapting them to other hardware. Keep a physical keyboard available for disk unlock and login. Read the short install scripts before running them. The [boot reference](boot/README.md) is separate and has no automatic installer.

## Tests and contributions

On a matching desktop with the [tablet dependencies](tablet/README.md#install) and recent systemd tools, run `./tests/check`. It validates shell syntax, udev rules, service files, simulated state transitions and the read-only hardware check. It does not install anything.

To run just the simulated microphone tests, use `python3 -B -m unittest discover -s microphone -v` with Python 3.11 or newer. They require no microphone access or administrator privileges.

After running `./tablet/build-keyboard`, use `python tests/install-sandbox.py` from the repository root. It installs to a temporary home, checks all four desktop launchers and verifies that a second install refuses to overwrite the first. It records systemd commands without starting a second controller.

Reports from other hardware are welcome. Include the model, kernel, desktop version, steps to reproduce, expected result and actual result. For charging issues include the two adapter readings before and after unplugging. Redact identifying details. Never attach private keys, full EFI dumps, unfiltered logs or personal images.

## Upstream projects and related work

- [Linux Surface](https://github.com/linux-surface/linux-surface), [iptsd](https://github.com/linux-surface/iptsd) and [wvkbd](https://github.com/jjsullivan5196/wvkbd) supply the kernel, touch daemon and keyboard. This repository contains the integration and tests. It does not redistribute those binaries.
- [Omarchy](https://github.com/omacom/omarchy) and [Hyprland](https://github.com/hyprwm/Hyprland) provide the desktop.
- [Surface Pro 4 AC status report](https://github.com/jakeday/linux-surface/issues/223) and [Omarchy power indicator discussion](https://github.com/omacom/omarchy/issues/12005) cover related symptoms. This project's workaround targets the missing adapter event on the tested Pro 4.
- For other convertible devices, see [omarchy-autorotate](https://github.com/nyo16/omarchy-autorotate) and [omarchy-tablet-mode](https://github.com/andreiyurik/omarchy-tablet-mode).

## License

The original fixes, scripts and documentation in this repository are available under the [MIT License](LICENSE). You can use, modify and share them, including commercially. Keep the copyright and permission notices in copies or substantial portions of the work.

Upstream projects such as Linux Surface, iptsd and wvkbd retain their own licenses.
