#!/usr/bin/python3 -IS
"""Restore the Surface Pro 4 ALC298 microphone setting lost across s2idle."""

import fcntl
import os
import signal
import struct
import sys
import time
from pathlib import Path

SOUND = Path("/sys/class/sound")
DMI = Path("/sys/class/dmi/id")
VENDOR = 0x20
INDEX = 0x79
AWAKE = 0x6000
BOOT = 0x6900
GET_INDEX = 0xD00
SET_INDEX = 0x500
GET_COEF = 0xC00
SET_COEF = 0x400
# Linux include/sound/hda_hwdep.h, _IOWR('H', 0x11, struct hda_verb_ioctl)
HDA_VERB = 0xC0084811


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def read(path):
    return path.read_text().strip()


def find_codec():
    require(
        read(DMI / "sys_vendor") == "Microsoft Corporation"
        and read(DMI / "product_name") == "Surface Pro 4",
        "Unsupported system",
    )
    matches = []
    for hw in SOUND.glob("hwC*D0"):
        card = hw.name[3:-2]
        if not card.isdigit() or not (hw / "vendor_id").exists():
            continue
        if (
            read(hw / "vendor_id") == "0x10ec0298"
            and read(hw / "subsystem_id") == "0x10ec108a"
            and read(hw / "revision_id") == "0x100103"
            and read(SOUND / ("card" + card) / "id") == "PCH"
            and "0x12 0x90a60140" in read(hw / "init_pin_configs").splitlines()
        ):
            matches.append(hw)
    require(len(matches) == 1, "Expected one matching ALC298 digital microphone")
    return matches[0]


def command(fd, node, verb, data=0):
    # The hardware interface uses the same ioctl for GET and SET.
    packet = struct.pack("=II", (node << 24) | (verb << 8) | data, 0)
    _, value = struct.unpack("=II", fcntl.ioctl(fd, HDA_VERB, packet))
    require(value != 0xFFFFFFFF, "HDA command rejected")
    return value


def coef(fd, new=None):
    # Keep the shared coefficient address selected for as little time as possible.
    previous = command(fd, VENDOR, GET_INDEX)
    require(previous <= 0xFFFF, "Invalid coefficient index")
    try:
        if new is not None:
            require(new in (BOOT, AWAKE), "Unexpected value")
            command(fd, VENDOR, SET_INDEX, INDEX)
            require(command(fd, VENDOR, GET_INDEX) == INDEX, "Index changed")
            command(fd, VENDOR, SET_COEF, new)
        command(fd, VENDOR, SET_INDEX, INDEX)
        return command(fd, VENDOR, GET_COEF)
    finally:
        command(fd, VENDOR, SET_INDEX, previous)


def update(fd, action):
    require(command(fd, 0, 0xF00) == 0x10EC0298, "Live codec mismatch")
    require(
        (command(fd, VENDOR, 0xF00, 0x10) >> 8) & 255 == 150,
        "Unexpected vendor coefficient layout",
    )
    value = coef(fd)
    if action == "status":
        return f"ALC298 coefficient 0x79 = {value:#06x}"
    require(action == "restore", "Invalid action")
    old, new = AWAKE, BOOT
    if value == new:
        return f"Already {new:#06x}, unchanged"
    require(value == old, f"Unknown state {value:#06x}, leaving unchanged")
    require(
        command(fd, 0x12, 0xF1C) == 0x411111F0,
        "Missing post-suspend pin signature, leaving unchanged",
    )
    require(coef(fd) == old, "State changed during check")
    try:
        require(coef(fd, new) == new, "Write did not take effect")
        time.sleep(0.025)
        require(coef(fd) == new, "Value did not hold")
    except Exception:
        if coef(fd) == new:
            require(coef(fd, old) == old, "Rollback failed")
        raise
    return f"ALC298 coefficient 0x79 {old:#06x} -> {new:#06x}, verified"


def main():
    require(
        len(sys.argv) == 2 and sys.argv[1] in ("status", "restore"),
        "Usage: sp4_mic.py status|restore",
    )
    hw = find_codec()
    require(
        "[s2idle]" in read(Path("/sys/power/mem_sleep")), "Expected s2idle sleep mode"
    )
    dev = Path("/dev/snd") / hw.name
    fd = os.open(dev, os.O_RDWR | os.O_CLOEXEC | os.O_NOFOLLOW | os.O_NONBLOCK)
    try:
        number = os.fstat(fd).st_rdev
        require(
            read(hw / "dev") == f"{os.major(number)}:{os.minor(number)}",
            "Sound device changed",
        )
        blocked = signal.pthread_sigmask(
            signal.SIG_BLOCK, {signal.SIGINT, signal.SIGTERM, signal.SIGHUP}
        )
        try:
            result = update(fd, sys.argv[1])
        finally:
            signal.pthread_sigmask(signal.SIG_SETMASK, blocked)
    finally:
        os.close(fd)
    print(result)


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError) as exc:
        sys.exit(f"sp4-mic: {exc}")
