"""Hardware-free tests. All HD Audio commands go to a simulated codec."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import sp4_mic as mic


class Codec:
    def __init__(self):
        self.index = 21
        self.value = 0x6000
        self.pin = 0x411111F0
        self.vendor = 0x10EC0298
        self.count = 150
        self.writes = []
        self.ignore = False

    def __call__(self, fd, node, verb, data=0):
        if (node, verb, data) == (0, 0xF00, 0):
            return self.vendor
        if (node, verb, data) == (0x20, 0xF00, 0x10):
            return self.count << 8
        if (node, verb, data) == (0x12, 0xF1C, 0):
            return self.pin
        if node == 0x20:
            if verb == 0xD00:
                return self.index
            if verb == 0x500:
                self.index = data
                return 0
            if self.index == 0x79 and verb == 0xC00:
                return self.value
            if self.index == 0x79 and verb == 0x400:
                self.writes.append(data)
                if not self.ignore:
                    self.value = data
                return 0
        raise AssertionError((node, verb, data))


class Tests(unittest.TestCase):
    def setUp(self):
        self.chip = Codec()
        self.enterContext(patch.object(mic, "command", self.chip))

    def tearDown(self):
        self.assertEqual(self.chip.index, 21)

    def test_restores_once(self):
        self.assertIn("verified", mic.update(None, "restore"))
        self.assertIn("unchanged", mic.update(None, "restore"))
        self.assertEqual(self.chip.writes, [0x6900])

    def test_status(self):
        self.assertIn("0x6000", mic.update(None, "status"))
        self.assertFalse(self.chip.writes)

    def test_refusal(self):
        for key, value in (
            ("pin", 0x90A60140),
            ("vendor", 0),
            ("count", 149),
            ("value", 0x6001),
        ):
            with (
                self.subTest(key=key),
                patch.object(self.chip, key, value),
                self.assertRaises(RuntimeError),
            ):
                mic.update(None, "restore")
        self.assertFalse(self.chip.writes)

    def test_ignored_write(self):
        self.chip.ignore = True
        with self.assertRaisesRegex(RuntimeError, "did not take effect"):
            mic.update(None, "restore")
        self.assertEqual(self.chip.writes, [0x6900])

    def test_rollback(self):
        with (
            patch.object(mic.time, "sleep", side_effect=OSError),
            self.assertRaises(OSError),
        ):
            mic.update(None, "restore")
        self.assertEqual(self.chip.writes, [0x6900, 0x6000])

    def test_machine(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            self.enterContext(patch.object(mic, "DMI", base))
            self.enterContext(patch.object(mic, "SOUND", base))
            files = {
                "sys_vendor": "Microsoft Corporation",
                "product_name": "Surface Pro 4",
                "hwC3D0/vendor_id": "0x10ec0298",
                "hwC3D0/subsystem_id": "0x10ec108a",
                "hwC3D0/revision_id": "0x100103",
                "card3/id": "PCH",
                "hwC3D0/init_pin_configs": "0x12 0x90a60140",
            }
            for name, value in files.items():
                (base / name).parent.mkdir(exist_ok=True)
                (base / name).write_text(value)
            self.assertEqual(mic.find_codec(), base / "hwC3D0")
            for name, value in files.items():
                with self.subTest(name=name):
                    (base / name).write_text("different")
                    with self.assertRaises(RuntimeError):
                        mic.find_codec()
                    (base / name).write_text(value)


if __name__ == "__main__":
    unittest.main()
