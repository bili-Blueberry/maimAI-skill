#!/usr/bin/env python3
"""Slide 轨迹符号与 ALPHA 命令在时间槽解析中的回归测试。"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from timeline_checker import parse_maidata  # noqa: E402


class TestSlideOperators(unittest.TestCase):
    def parse(self, chart: str):
        text = f"&first=0\n&inote_1={chart}\n"
        return parse_maidata(text)

    def test_touch_slide_arc_pair_preserves_time_slots(self):
        """`<` / `>` 组成的 Touch Slide 不能被当成尖括号标签删除。"""
        _, elapsed, comma_slots, _, _, _ = self.parse(
            "A1<A3[8:1],B1>B3[8:1],"
        )
        self.assertEqual(comma_slots, 1)
        self.assertAlmostEqual(elapsed, 1.0)

    def test_number_key_slide_arc_pair_preserved(self):
        _, elapsed, comma_slots, _, _, _ = self.parse(
            "1<5[8:1],2>8[8:1],"
        )
        self.assertEqual(comma_slots, 1)
        self.assertAlmostEqual(elapsed, 1.0)

    def test_alpha_command_internal_comma_not_counted(self):
        """ALPHA 命令 `<命令*参数>` 内部逗号仍需剔除，不计入时间槽。"""
        _, elapsed, comma_slots, _, _, _ = self.parse(
            '<TEXT*("副歌开始",2)>1,2,'
        )
        self.assertEqual(comma_slots, 1)
        self.assertAlmostEqual(elapsed, 1.0)

    def test_chinese_alpha_command_stripped(self):
        _, elapsed, comma_slots, _, _, _ = self.parse(
            "<效果*(False,0.2)>1,2,"
        )
        self.assertEqual(comma_slots, 1)
        self.assertAlmostEqual(elapsed, 1.0)


if __name__ == "__main__":
    unittest.main()
