# Type Cover, automatic rotation and touch keyboard

For a Surface Pro 4 using Omarchy's Lua-based Hyprland configuration and UWSM session. This controller talks to Hyprland at runtime. It leaves the saved monitor files alone. Disable any competing autorotation service first.

## Check compatibility

Run `./tools/check-surface` in the desktop with the cover attached. Check for the following before installing.

- The internal panel is `eDP-1`, the IIO sensor is `accel_3d`, and an IPTS touch device is present. For touch setup see [the hardware notes](../docs/hardware.md).
- The tested Type Cover switch identifies as `045e:09c0`. The access rule matches a **switch-only** device with no keyboard capabilities. Do not grant broad access to `/dev/input` or add yourself to the input group. A different vendor/product pair needs separate validation.
- Hyprland accepts `hyprctl eval` and Lua calls to `hl.monitor` and `hl.device`. This was tested on Hyprland 0.57.2. Log in through Omarchy's normal UWSM session.

## Install

Use the repository root as your working directory. The build fetches [wvkbd](https://github.com/jjsullivan5196/wvkbd/tree/a7a1d7fd0af0a0bb0bb5e193eb849078ad9095a6) at a pinned revision. The US International desktop layout is built locally. The sensor reader uses IIO directly.

```sh
omarchy pkg add python python-gobject gtk4 gtk4-layer-shell desktop-file-utils jq git gcc make pkgconf wayland libxkbcommon pango
./tablet/build-keyboard
python tablet/test_state.py
cat tablet/72-surface-type-cover-switch.rules tablet/setup-switch
sudo ./tablet/setup-switch
./tablet/install-user
```

Only the switch access rule needs a root helper. The user installer refuses to overwrite an existing installation. Reattach the cover if the seat permission has not taken effect. Keep a physical keyboard for disk unlock, login and the lock screen.

## Try it

1. Run `~/.local/bin/surface-tablet status`. The attached cover should report `typing`. A value of `unreadable` means the switch exists but the session cannot read it.
2. Detach the cover or fold it behind the tablet. Hold the screen upright and turn it. Two consistent sensor readings select the new direction. Flat and diagonal positions preserve the last direction.
3. Tap a text field, then the keyboard button on the right. The rotation button locks landscape. Tap again to resume rotation.
4. Return the cover to typing position. Confirm landscape, touch alignment, typing and hidden controls. An external monitor also keeps the internal display in landscape.

| Launcher | Action |
| --- | --- |
| Surface Tablet Mode | `surface-tablet tablet` forces tablet mode |
| Surface Landscape | `surface-tablet landscape` returns to landscape |
| Surface Keyboard | `surface-tablet keyboard` toggles the keyboard |
| Surface Auto Mode | `surface-tablet auto` clears manual overrides |

Manual mode ends on the next Type Cover state change. The service targets the panel, IPTS touch and virtual stylus together. Physically test pen positions at each edge if you use one.

### If it works manually but skips login

Check `journalctl --user -b -u surface-tablet.service`. On this system, the service originally ran before Hyprland's socket was exported. The included unit waits for `wayland-session-waitenv.service` before checking `HYPRLAND_INSTANCE_SIGNATURE`. Check with `systemctl --user status surface-tablet` after login. Use `systemctl --user restart surface-tablet` in a running session to retry.

## Disable or uninstall

To pause automation, run `systemctl --user disable --now surface-tablet.service` followed by `hyprctl reload`. Restore with `systemctl --user enable --now surface-tablet.service`.

For complete removal after disabling, remove these files if they belong to this installation. Keep any customizations you made.

- `~/.local/bin/surface-tablet` (link), `~/.local/lib/surface-tablet/{surface-tablet,wvkbd-deskintl}`
- `~/.config/systemd/user/surface-tablet.service`, then run `systemctl --user daemon-reload`
- `~/.local/share/applications/surface-tablet-{tablet,landscape,keyboard,auto}.desktop`, then run `update-desktop-database ~/.local/share/applications`
- `/etc/udev/rules.d/72-surface-type-cover-switch.rules`, then run `sudo udevadm control --reload` and reconnect the cover
