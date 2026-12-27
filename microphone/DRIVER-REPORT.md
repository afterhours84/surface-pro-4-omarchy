# Surface Pro 4 ALC298 left digital mic static after s2idle

## Observed behavior

On a freshly booted Surface Pro 4 the two internal mic channels are quiet in a quiet room. After s2idle the left channel produces loud, persistent static. A direct stereo ALSA test reproduces it with PipeWire routing bypassed. The problem survived a verified runtime suspend and resume of the codec and controller. An earlier [linux-surface report](https://github.com/linux-surface/linux-surface/issues/289#issuecomment-936842602) describes similar symptoms.

## Hardware

- Microsoft Corporation Surface Pro 4, Arch Linux with Omarchy, kernel 7.3.10-arch1-1-surface
- Intel Sunrise Point-LP HD Audio 8086:9d70 revision 21, PCI subsystem 8086:7270
- Realtek ALC298 at address 0, ID 10ec:0298, codec subsystem 10ec:108a, revision 0x100103
- Internal digital mic pin 0x12, selector 0x22 at input 5, capture converter 0x09

## Reproduction and isolation

1. Compare the raw internal channels after boot with the room quiet. Use 48 kHz signed 16-bit stereo at 0 dB gain and 0 dB internal mic boost. Ignore the initial 500 ms.
2. Enter s2idle, resume, verify the suspend in the kernel log, and repeat with the same gain. In the first pair of eight-second checks, left median RMS changed from −73.61 to −20.98 dBFS and right from −74.12 to −73.54 dBFS.
3. On another boot, compare the HDA state before and after suspend. The live default configuration at pin 0x12 changed from 0x90a60140 to 0x411111f0. Pin control stayed 0x20 and the selector stayed at 5. Restoring pin configuration alone did not resolve the static.
4. Vendor node 0x20 coefficient 0x79 changed from 0x6900 to 0x6000. Restoring this one value resolved the static. Reintroducing the post-suspend value reproduced the static. Restoring the boot value resolved it again. See the [measurements](README.md#evidence).
5. A subsequent 22-second s2idle cycle with the userspace repair enabled reproduced the coefficient change. The service restored and verified the value on resume. Both raw channels then measured near −74 dBFS.

## Request for driver review

Could maintainers confirm what the 0x0900 difference controls on this revision and whether this state should be restored during codec resume? The [ALC269 family resume path](https://github.com/gregkh/linux/blob/v7.3.10/sound/hda/codecs/realtek/alc269.c#L990) and [Realtek coefficient helpers](https://github.com/gregkh/linux/blob/v7.3.10/sound/hda/codecs/realtek/realtek.c#L10) are relevant for checking ordering and synchronization. A kernel solution could validate the boot state and serialize the operation with the driver's coefficient mutex.

The observations establish the effect of the setting on one device. They do not establish which component lost the state, whether other revisions share it or whether the two differing bits have independent functions. No kernel patch was tested.
