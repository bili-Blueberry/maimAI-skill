#!/usr/bin/env python3
"""timeline_checker 多难度谱面隔离测试（对应 Issue #2）。"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import timeline_checker as tc  # noqa: E402


MAIDATA = """\
&first=0
&wholebpm=180
&inote_4=(120){4}1,2,
3,
&des_5=谱师
&inote_5=(120){4}1,2,3,4,
5,6,
"""


class ParseMaidataSlotTests(unittest.TestCase):
    def test_selected_slot_isolated(self):
        first, elapsed, comma_slots, bpm_changes, grid_changes, _ = (
            tc.parse_maidata(MAIDATA, slot=4)
        )
        self.assertEqual(first, 0.0)
        self.assertAlmostEqual(elapsed, 1.5)
        self.assertEqual(comma_slots, 2)
        self.assertEqual(bpm_changes, 1)
        self.assertEqual(grid_changes, 1)

        first, elapsed, comma_slots, bpm_changes, grid_changes, _ = (
            tc.parse_maidata(MAIDATA, slot=5)
        )
        self.assertEqual(first, 0.0)
        self.assertAlmostEqual(elapsed, 3.0)
        self.assertEqual(comma_slots, 5)
        self.assertEqual(bpm_changes, 1)
        self.assertEqual(grid_changes, 1)

    def test_default_uses_first_slot(self):
        by_default = tc.parse_maidata(MAIDATA)
        slot4 = tc.parse_maidata(MAIDATA, slot=4)
        self.assertEqual(by_default[1:5], slot4[1:5])

    def test_unknown_slot_raises_with_available(self):
        with self.assertRaises(ValueError) as ctx:
            tc.parse_maidata(MAIDATA, slot=9)
        self.assertIn("&inote_9=", str(ctx.exception))
        self.assertIn("4", str(ctx.exception))
        self.assertIn("5", str(ctx.exception))

    def test_multi_slot_warning_names_selected(self):
        _, _, _, _, _, warnings = tc.parse_maidata(MAIDATA, slot=5)
        self.assertTrue(any("多个难度" in w and "5" in w for w in warnings))


if __name__ == "__main__":
    unittest.main()
