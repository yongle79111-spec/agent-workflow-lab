#!/usr/bin/env python3
"""不变量测试10项: 解析层+流水线账本语义稳定性。"""
import copy, unittest
import parser, pipeline

BASE = """性别：男
五行局数：木三局
生年四化：[廉贞化禄] [破军化权] [武曲化科] [太阳化忌]
命 宫 [来因] [丙寅] [虚岁3-12]
主星：[紫微(庙)] [天府(得)]
辅星：[左辅(庙)]
官 禄 宫 [身宫] [庚午] [虚岁43-52]
主星：[太阳(陷)[生年忌]]
财 帛 宫 [甲戌] [虚岁83-92]
主星：[廉贞(庙)[生年禄]] [天相(得)]
田 宅 宫 [己巳] [虚岁33-42]
主星：[武曲(旺)[生年科]]
父母宫 [丁卯] [虚岁13-22]
主星：[破军(旺)[生年权]]
"""

def semantics(chart):
    def stars(bucket):
        return [(s["name"], s["brightness"], s["transform"]) for s in bucket]
    return {p["name"]: (stars(p["major_stars"]), stars(p["minor_stars"]),
                         stars(p["small_stars"]),
                         [(x["star"], x["transform"], x["direction"])
                          for x in p["self_transform"]],
                         p["branch"], p["stem"], p["decade_range"],
                         sorted(p["tags"])) for p in chart["palaces"]}

class Invariants(unittest.TestCase):
    def test_01_self_transform_not_change_birth(self):
        a = parser.parse(BASE)["birth_transforms"]
        b = parser.parse(BASE.replace("[紫微(庙)]","[紫微(庙)[↓忌][↑禄]]"))["birth_transforms"]
        self.assertEqual(a, b)
    def test_02_palace_order(self):
        blocks = BASE.split("官 禄 宫")
        swapped = blocks[0].replace("命 宫 [来因] [丙寅] [虚岁3-12]\n主星：[紫微(庙)] [天府(得)]\n辅星：[左辅(庙)]\n","") \
            + "命 宫 [来因] [丙寅] [虚岁3-12]\n主星：[紫微(庙)] [天府(得)]\n辅星：[左辅(庙)]\n官 禄 宫" + blocks[1]
        self.assertEqual(semantics(parser.parse(BASE)), semantics(parser.parse(swapped)))
    def test_03_whitespace_punct(self):
        variant = BASE.replace("主星：[紫微(庙)] [天府(得)]","主星 : 紫微(庙)、天府(得)")
        self.assertNotEqual(BASE, variant)
        self.assertEqual(semantics(parser.parse(BASE)), semantics(parser.parse(variant)))
    def test_04_unknown_field_no_pollution(self):
        variant = BASE.replace("辅星：[左辅(庙)]",
            "辅星：[左辅(庙)]\n未知字段 : 紫微[旺][化禄]、天喜[旺]\n[神秘字段]：[天府[庙]] [太阳[生年忌]]")
        self.assertNotEqual(BASE, variant)
        a, b = parser.parse(BASE), parser.parse(variant)
        self.assertEqual(semantics(a), semantics(b))
        self.assertEqual(a["birth_transforms"], b["birth_transforms"])
        self.assertTrue(b["completeness"]["unsupported"])
        self.assertTrue(any("未支持内容已隔离" in d
                            for d in b["completeness"]["degraded_conclusions"]))
    def test_05_delete_palace_no_pollution(self):
        variant = BASE.replace("田 宅 宫 [己巳] [虚岁33-42]\n主星：[武曲(旺)[生年科]]\n","")
        self.assertNotEqual(BASE, variant)
        a, b = semantics(parser.parse(BASE)), semantics(parser.parse(variant))
        for name in a:
            if name != "田宅宫": self.assertEqual(a[name], b[name], name)
    def test_06_tag_order(self):
        a = parser.parse("财帛宫 [来因][身宫] [甲戌]\n主星：廉贞(庙)")
        b = parser.parse("财帛宫 [身宫][来因] [甲戌]\n主星：廉贞(庙)")
        pa = [p for p in a["palaces"] if p["name"]=="财帛宫"][0]
        pb = [p for p in b["palaces"] if p["name"]=="财帛宫"][0]
        self.assertEqual(sorted(pa["tags"]), sorted(pb["tags"]))
        self.assertEqual(a["shen_gong"], b["shen_gong"])
    def test_07_synonym_format(self):
        a = parser.parse("五行局：木三局\n命宫 [丙寅]\n主星：紫微(庙)")
        b = parser.parse("五行局数：木三局\n【命宫】丙寅\n主星：[紫微(庙)]")
        self.assertEqual(a["five_element_bureau"], b["five_element_bureau"])
        self.assertEqual(semantics(a), semantics(b))
    def test_08_deterministic(self):
        self.assertEqual(parser.parse(BASE), parser.parse(BASE))
    def test_09_missing_no_fabrication(self):
        c = parser.parse("命宫 [丙寅]\n主星：紫微(庙)")
        self.assertEqual(c["birth_transforms"], {"lu":None,"quan":None,"ke":None,"ji":None})
        self.assertEqual(sum(len(p["major_stars"]) for p in c["palaces"]), 1)
    def test_10_downstream_stable(self):
        out1,_ = pipeline.run(BASE, age=45)
        variant = BASE.replace("主星：[紫微(庙)] [天府(得)]","主星 : 紫微(庙)、天府(得)")
        out2,_ = pipeline.run(variant, age=45)
        self.assertEqual(out1["topics"], out2["topics"])
        self.assertEqual(out1["conflicts"], out2["conflicts"])

    def test_11_unknown_field_downstream_scoring(self):
        variant = BASE.replace("主星：[太阳(陷)[生年忌]]",
            "主星：[太阳(陷)[生年忌]]\n未知字段 : 紫微[旺][化禄]、天府[庙]")
        self.assertNotEqual(BASE, variant)
        out1,_ = pipeline.run(BASE, age=45)
        out2,_ = pipeline.run(variant, age=45)
        self.assertEqual(out1["topics"], out2["topics"])
        self.assertEqual(out1["conflicts"], out2["conflicts"])

if __name__ == "__main__":
    unittest.main()
