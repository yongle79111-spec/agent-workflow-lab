#!/usr/bin/env python3
"""解析器回归: 宫位标题标签/五行局数/未知标题防污染/星曜归属逐宫核对。"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import parser as chart_parser  # noqa: E402

EXPECTED_MAJOR = {
    "命宫": ["紫微", "天府"], "兄弟宫": ["太阴"], "夫妻宫": ["贪狼"],
    "子女宫": ["巨门"], "财帛宫": ["廉贞", "天相"], "疾厄宫": ["天梁"],
    "迁移宫": ["七杀"], "交友宫": ["天同"], "官禄宫": ["太阳"],
    "田宅宫": ["武曲"], "福德宫": ["天机"], "父母宫": ["破军"],
}
EXPECTED_DECADE = {
    "命宫": [3, 12], "兄弟宫": [113, 122], "夫妻宫": [103, 112],
    "子女宫": [93, 102], "财帛宫": [83, 92], "疾厄宫": [73, 82],
    "迁移宫": [63, 72], "交友宫": [53, 62], "官禄宫": [43, 52],
    "田宅宫": [33, 42], "福德宫": [23, 32], "父母宫": [13, 22],
}


def by_name(chart):
    return {p["name"]: p for p in chart["palaces"]}


class TestNativeSample(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        text = (Path(__file__).parent / "samples/native_sample.txt").read_text(
            encoding="utf-8")
        cls.chart = chart_parser.parse(text)
        cls.palaces = by_name(cls.chart)

    def test_twelve_palaces_and_star_attribution(self):
        self.assertEqual([p["name"] for p in self.chart["palaces"]],
                         list(EXPECTED_MAJOR))
        for name, stars in EXPECTED_MAJOR.items():
            p = self.palaces[name]
            self.assertTrue(p["present"], name)
            self.assertEqual([s["name"] for s in p["major_stars"]], stars, name)
            self.assertEqual(p["decade_range"], EXPECTED_DECADE[name], name)

    def test_bureau_transforms_tags(self):
        self.assertEqual(self.chart["five_element_bureau"], "木三局")  # 五行局数字段
        self.assertEqual(self.chart["birth_transforms"],
                         {"lu": "廉贞", "quan": "破军", "ke": "武曲", "ji": "太阳"})
        self.assertEqual(self.palaces["命宫"]["tags"], ["来因"])
        self.assertEqual(self.palaces["官禄宫"]["tags"], ["身宫"])
        self.assertEqual(self.chart["shen_gong"], "午")
        self.assertEqual(self.chart["extensions"]["unparsed_lines"], [])
        self.assertEqual(self.chart["completeness"]["missing"], [])


class TestHeaderTagsAndBureauNames(unittest.TestCase):
    def test_multi_tag_header(self):
        chart = chart_parser.parse(
            "五行局：火六局\n"
            "├ 财 帛 宫 [来因][身宫] [甲戌] [虚岁83-92]\n"
            "│ └ 主星：[廉贞(庙)[化禄]]\n")
        p = by_name(chart)["财帛宫"]
        self.assertEqual(chart["five_element_bureau"], "火六局")
        self.assertEqual(p["tags"], ["来因", "身宫"])
        self.assertEqual((p["stem"], p["branch"], p["decade_range"]),
                         ("甲", "戌", [83, 92]))
        self.assertEqual([s["name"] for s in p["major_stars"]], ["廉贞"])
        self.assertEqual(chart["shen_gong"], "戌")

    def test_bureau_number_field_name(self):
        chart = chart_parser.parse("五行局数：水二局\n")
        self.assertEqual(chart["five_element_bureau"], "水二局")


class TestUnknownTitleNoPollution(unittest.TestCase):
    def test_unknown_palace_title_terminates_previous(self):
        chart = chart_parser.parse(
            "【命宫】丙寅\n主星：紫微(庙)\n"
            "├ 未 知 宫 [丁丑]\n│ └ 主星：[太阴(旺)]\n"
            "【官禄宫】庚午\n主星：太阳(陷)\n")
        palaces = by_name(chart)
        self.assertEqual([s["name"] for s in palaces["命宫"]["major_stars"]],
                         ["紫微"])  # 太阴不得污染命宫
        self.assertFalse(palaces["兄弟宫"]["present"])
        self.assertEqual([s["name"] for s in palaces["官禄宫"]["major_stars"]],
                         ["太阳"])
        self.assertTrue(any("未 知 宫" in ln
                            for ln in chart["extensions"]["unparsed_lines"]))

    def test_bracketed_unknown_title_terminates_previous(self):
        # Windows Codex终验复现: 【未知宫】丁丑 裸干支式未知标题
        chart = chart_parser.parse(
            "【命宫】丙寅\n主星：紫微(庙)\n"
            "【未知宫】丁丑\n主星：太阴(旺)\n")
        self.assertEqual(
            [s["name"] for s in by_name(chart)["命宫"]["major_stars"]], ["紫微"])

    def test_known_palace_unknown_tag_terminates_previous(self):
        chart = chart_parser.parse(
            "【命宫】丙寅\n主星：紫微(庙)\n"
            "├ 兄 弟 宫 [未知标签] [丁丑]\n│ └ 主星：[太阴(旺)]\n")
        palaces = by_name(chart)
        self.assertEqual([s["name"] for s in palaces["命宫"]["major_stars"]],
                         ["紫微"])
        self.assertFalse(palaces["兄弟宫"]["present"])

    def test_empty_palace_stays_empty(self):
        chart = chart_parser.parse(
            "【命宫】丙寅\n主星：紫微(庙)\n"
            "【兄弟宫】丁丑\n主星：无\n辅星：右弼(得)\n"
            "【夫妻宫】丙子\n主星：贪狼(平)\n")
        palaces = by_name(chart)
        self.assertEqual(palaces["兄弟宫"]["major_stars"], [])  # 空宫不串星
        self.assertEqual([s["name"] for s in palaces["兄弟宫"]["minor_stars"]],
                         ["右弼"])
        self.assertEqual([s["name"] for s in palaces["夫妻宫"]["major_stars"]],
                         ["贪狼"])


if __name__ == "__main__":
    unittest.main(verbosity=2)

class UnknownFieldIsolation(unittest.TestCase):
    VARIANTS = [
        "未知字段 : 紫微[旺]",
        "未知字段：紫微[旺][化禄]、天府[庙]",
        "未知字段:紫微(旺),天府(庙)",
        "[未知字段]：[紫微[旺]] [天府[庙]]",
        "【未知字段】 : 紫微[旺] 天府[庙]",
        "[未知字段] 紫微[旺]",
        "神秘 字段 ： 紫微[旺][↓忌]",
    ]
    def test_unknown_key_variants_isolated(self):
        for line in self.VARIANTS:
            with self.subTest(line=line):
                c = chart_parser.parse(f"官禄宫[壬戌]\n主星 : 无\n{line}")
                p = [x for x in c["palaces"] if x["name"] == "官禄宫"][0]
                self.assertEqual(p["major_stars"] + p["minor_stars"] + p["small_stars"], [])
                self.assertEqual(p["self_transform"], [])
                self.assertEqual(c["birth_transforms"],
                                 {"lu": None, "quan": None, "ke": None, "ji": None})
                self.assertTrue(c["completeness"]["unsupported"])
                self.assertTrue(c["extensions"]["unparsed_lines"])
    def test_keyless_star_line_still_compatible(self):
        c = chart_parser.parse("官禄宫[壬戌]\n紫微(庙)、天府(得)")
        p = [x for x in c["palaces"] if x["name"] == "官禄宫"][0]
        self.assertEqual([s["name"] for s in p["major_stars"]], ["紫微", "天府"])
        c = chart_parser.parse("官禄宫[壬戌]\n[主星]：紫微(庙)")
        p = [x for x in c["palaces"] if x["name"] == "官禄宫"][0]
        self.assertEqual([s["name"] for s in p["major_stars"]], ["紫微"])

if __name__ == "__main__":
    unittest.main()
