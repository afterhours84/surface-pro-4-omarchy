# Touch, cameras and two-finger scrolling

Start with `./tools/check-surface` in your desktop session. It looks at local system state and does not activate the camera, collect serial numbers or upload a report. Review any diagnostic output before sharing.

## Touchscreen and pen

The [Linux Surface installation guide](https://github.com/linux-surface/linux-surface/wiki/Installation-and-Setup) covers its signed Arch packages. Follow the Arch instructions appropriate to your bootloader and review [our Secure Boot notes](../boot/README.md) before changing what starts by default. Keep a known working kernel available. The test setup uses the Linux Surface kernel's IPTS driver and the upstream [iptsd](https://github.com/linux-surface/iptsd) daemon. An isolated out-of-tree driver build was unnecessary.

1. Check `uname -r` for a running Surface kernel. An installed package alone does not select it at boot.
2. Check `modinfo -F signer ipts` and `systemctl list-units 'iptsd@*.service'`. The matching HID device should start iptsd through udev.
3. Check `hyprctl -j devices | jq '.touch[].name'`. Look for an IPTS virtual touchscreen. If touch is disabled in Omarchy, use `omarchy device touchscreen on`.
4. Test taps, drag and multiple contacts with the [offline touch pad](checklist.html). Test the pen separately. A listed stylus device does not demonstrate pressure or palm rejection.

If a damaged panel sends unwanted input, keep a physical keyboard attached and run `omarchy device touchscreen off`. The [upstream feature matrix](https://github.com/linux-surface/linux-surface/wiki/Supported-Devices-and-Features) covers other models.

## Front and rear cameras

On the tested Surface Pro 4, both visible-light cameras delivered frames at 720p through libcamera and PipeWire. The IPU3 pipeline used generic color tuning. The [Linux Surface camera matrix](https://github.com/linux-surface/linux-surface/wiki/Camera-Support) lists the OV5693 front and OV8865 rear sensors, with OV7251 infrared unsupported. Test color, orientation, focus and conferencing apps independently.

On an up-to-date Omarchy system, these are the packages used here.

```sh
omarchy pkg add libcamera libcamera-ipa libcamera-tools pipewire-libcamera gst-plugin-libcamera snapshot
```

Log out and back in to let the media services load the plugin. The first two commands below list devices. The third opens the Camera app and may activate the front camera. Use it in a private location.

```sh
cam -l
wpctl status
snapshot
```

Switch between front and rear. If `cam -l` sees both but a browser cannot, check PipeWire's video sources and the site's camera permission. In the tested Chrome and Chromium builds we enabled the WebRTC PipeWire camera feature in the user flags file.

- Google Chrome reads `~/.config/chrome-flags.conf` on this setup. Chromium uses `~/.config/chromium-flags.conf`.
- Back up the file. If a line already starts with `--enable-features=`, append `,WebRtcPipeWireCamera` **once** to its comma-separated list. Keep all existing features.
- If no such line exists, the complete new line is `--enable-features=WebRtcPipeWireCamera`.
- Fully exit the browser and reopen it. Check both cameras in a private call preview. Browser versions and packaging vary. To undo, remove just that feature or restore the backup.

## Reverse Type Cover scrolling

For Lua-based Hyprland, check `hyprctl getoption input:touchpad:natural_scroll`. If it is false and the page moves opposite to your fingers, back up `~/.config/hypr/input.lua` and add the following override. If it is already true and you prefer the reverse, set it to false.

```lua
hl.config({
  input = {
    touchpad = { natural_scroll = true },
  },
})
```

Run `hyprctl reload` and `hyprctl configerrors`. The latter should print no errors. Check the setting again. This applies to touchpads and leaves the mouse-wheel direction and scroll speed alone. Remove the override and reload to revert.
