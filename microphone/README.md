# Surface Pro 4 stereo microphone after suspend

On one Surface Pro 4, the built-in microphone worked on a fresh boot. After suspend, the left input produced constant loud static even on a raw ALSA recording. Restoring one volatile Realtek ALC298 setting brought both capture channels back. This package performs that check after ordinary systemd suspend. It leaves the audio routing, gain and kernel intact.

This is an experimental userspace repair for a specific hardware state. It uses privileged HD Audio commands. Only use it if your hardware and symptoms match and you can verify the two values below. The service never captures audio.

## Evidence

Tests used Linux 7.3.10-arch1-1-surface on Arch Linux with Omarchy, Intel HDA and the internal digital microphone. The comparison used raw `hw:PCH,0` at 48 kHz, signed 16-bit stereo, with capture and internal mic boost both at 0 dB. Figures are median RMS in dBFS from 250 ms windows after skipping the first 500 ms. More negative values are quieter. The first five rows used 3–4 seconds of audio each. The last used 8 seconds. Nothing was saved except measurements.

| Stage | Node 0x20, index 0x79 | Left | Right |
| --- | --- | ---: | ---: |
| Fresh boot | 0x6900 | −73.43 | −75.89 |
| After s2idle | 0x6000 | −20.99 | −61.35 |
| Restore that coefficient alone | 0x6900 | −71.69 | −72.37 |
| Put the bad value back for comparison | 0x6000 | −20.88 | −73.90 |
| Restore again with this helper | 0x6900 | −75.37 | −75.08 |
| Second s2idle with service enabled | 0x6900 | −74.42 | −74.72 |

The last reading followed a verified 22-second suspend. The service saw 0x6000 on resume and restored 0x6900 without manual intervention. The physical stereo input remained the default. See the [driver report](DRIVER-REPORT.md) for details.

A separate speaking test at the normal 28% input volume gave distinct signals on the two raw channels. Peaks after the first second were −9.64 and −12.36 dBFS with no clipped samples. These playback-free checks do not assess echo cancellation or call quality.

The comparison identifies a setting that corrects the symptom on the tested machine. The purpose of the two changed bits and the reason they get lost are still unknown. Other machines, kernels, hibernate and hybrid sleep have not been tested.

## Check the hardware first

Requires systemd, Python 3 and a kernel that allows root to use the HDA hardware-dependent device. Review the files before running privileged commands. Do not relax security settings if the kernel refuses access. Close audio clients and disconnect wired headsets during manual testing. Keep speakers quiet.

1. Run `python3 -B -m unittest -v` in this directory. The simulated tests use no sound hardware.
2. On a fresh boot with working stereo, run `sudo /usr/bin/python3 -I -S ./sp4_mic.py status`. Expect `0x6900`.
3. Suspend and wake normally. If the left channel has developed constant noise, repeat the status command. Only continue if the new value is `0x6000`.
4. Run `sudo /usr/bin/python3 -I -S ./sp4_mic.py restore` for one manual repair. Verify that quiet levels and speech are healthy on both channels before enabling automatic repair.

The status command reads the coefficient by temporarily selecting its address and restoring the prior index. It does not write coefficient data. The helper requires Microsoft Corporation Surface Pro 4, s2idle, a PCH ALC298 at codec address 0, ID 10ec:0298, subsystem 10ec:108a, revision 0x100103, 150 vendor coefficients and initial pin 0x12 configuration 0x90a60140. A change also requires live pin configuration 0x411111f0. A healthy value is left alone. An unrecognized state causes an error.

The helper rechecks the old value, writes just index 0x79, verifies it twice and restores the coefficient address. It attempts to undo a failed check only if the new value can still be read. Separate HDA calls cannot hold the kernel driver's internal coefficient lock throughout the operation. Avoid running other codec tools concurrently. A driver fix would be preferable for wider deployment.

## Install on a matching machine

Run these commands from this directory after the manual test passes.

```sh
sudo /usr/bin/bash ./install install
systemctl is-enabled sp4-mic-resume.service
```

The installer copies the helper to `/usr/local/libexec/sp4-mic` and the system service to `/etc/systemd/system/sp4-mic-resume.service`. It runs the service once before enabling it. A successful one-shot service normally shows as inactive afterward. On each normal systemd suspend, it runs after `systemd-suspend.service` returns and before `suspend.target` finishes. It has no background loop. No kernel rebuild, firmware flashing or Secure Boot changes are needed on the tested system.

After the next wake, check the log and the actual microphone. The expected log reports a verified change from `0x6000` to `0x6900` or that the correct value was already present. If the service fails, check the hardware and kernel versions before proceeding. Leave the checks in place.

```sh
journalctl -b -u sp4-mic-resume.service --no-pager
```

This package does not change PipeWire, WirePlumber, mute settings or the default input. Choose the physical stereo microphone when testing, especially if you already have a mono virtual source.

## Remove

```sh
sudo /usr/bin/bash ./install uninstall
```

Use the same files as for installation. Removal checks both copies, disables the service and removes its files. The current volatile setting is left alone. Reboot for normal kernel initialization. If you changed audio routing separately, restore that separately too.

Released under the MIT license. See [LICENSE](LICENSE).
