"""Tests with a fake display and cover. No desktop changes."""

import json
import runpy
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

m = runpy.run_path(str(Path(__file__).with_name("surface-tablet")))


class Tablet(unittest.TestCase):
    def test_axes(self):
        for sample, result in [
            ((0, -8, -5), 0),
            ((9, 0, -1), 1),
            ((0, 8, 1), 2),
            ((-9, 0, -2), 3),
        ]:
            self.assertEqual(m["TRANSFORM"][m["orientation_for"](*sample)], result)
        for sample in ((0, 0, 0), (1, 1, 9.8), (6, 6, 2), (30, 1, 0)):
            self.assertIsNone(m["orientation_for"](*sample))

    def test_display(self):
        ctl = m["panel_config"]
        for t in range(4):
            single = {
                "name": "eDP-1",
                "x": 0,
                "y": 0,
                "scale": 2,
                "transform": (t + 1) % 4,
            }
            devices = {
                "touch": [
                    {"name": "iptsd-virtual-touchscreen-1b96:006a"},
                    {"name": "other"},
                ],
                "tablets": [{"name": "iptsd-virtual-stylus-1b96:006a"}],
            }
            hypr = Mock(side_effect=[json.dumps([single]), json.dumps(devices), "ok"])
            with patch.dict(ctl.__globals__, hypr=hypr):
                self.assertEqual(ctl(t), t)
                lua = hypr.call_args.args[1]
                self.assertEqual(lua.count("transform=" + str(t)), 3)
                self.assertNotIn("other", lua)

    def test_external_monitor_and_disconnected_panel(self):
        ctl = m["panel_config"]
        panel = {"name": "eDP-1", "transform": 1, "x": 0, "y": 0, "scale": 2}
        external = {"name": "DP-1"}
        devices = {"touch": [{"name": "unrelated-mouse"}], "tablets": []}
        hypr = Mock(
            side_effect=[json.dumps([panel, external]), json.dumps(devices), "ok"]
        )
        with patch.dict(ctl.__globals__, hypr=hypr):
            self.assertEqual(ctl(3), 0)
            lua = hypr.call_args.args[1]
            self.assertIn('output="eDP-1"', lua)
            self.assertIn("transform=0", lua)
            self.assertNotIn('output="DP-1"', lua)
            self.assertNotIn("hl.device", lua)
        hypr = Mock(return_value=json.dumps([external]))
        with patch.dict(ctl.__globals__, hypr=hypr):
            self.assertIsNone(ctl(1))
            hypr.assert_called_once_with("-j", "monitors")

    def test_switch(self):
        c = m["Controller"].__new__(m["Controller"])
        c.cover = None
        c.keyboard = None
        c.sensor = Mock()
        c.apply = Mock()
        c.hide_keys = Mock()
        for state, expected in [
            ("typing", False),
            ("folded", True),
            ("detached", True),
            ("typing", False),
        ]:
            c.set_cover(state)
            self.assertEqual(c.tablet, expected)
            c.sensor.assert_called_with(expected)
        c.set_cover("folded")
        c.action("lock")
        self.assertTrue(c.locked)
        c.sensor.assert_called_with(False)
        c.keyboard = True
        c.set_cover("typing")
        c.hide_keys.assert_called_once()
        self.assertFalse(c.locked)
        self.assertFalse(c.tablet)


if __name__ == "__main__":
    unittest.main()
