#!/usr/bin/env python3
"""黄金基准逐字段比对: expected 人工独立核对, 非解析器生成。"""
import json, pathlib, unittest
import parser

DATA = json.loads((pathlib.Path(__file__).parent/"golden/golden.json").read_text(encoding="utf-8"))

class Golden(unittest.TestCase):
    def test_cases(self):
        for case in DATA["cases"]:
            with self.subTest(case=case["id"]):
                chart = parser.parse(case["input"]); exp = case["expected"]
                by = {p["name"]: p for p in chart["palaces"]}
                for f in ("gender","five_element_bureau","ming_gong","shen_gong"):
                    if f in exp: self.assertEqual(chart[f], exp[f], f)
                for k,v in exp.get("birth_transforms",{}).items():
                    self.assertEqual(chart["birth_transforms"][k], v, k)
                for name, pe in exp.get("palaces",{}).items():
                    p = by[name]
                    for f in ("branch","stem","decade_range","annual_years","annual_ages",
                              "minor_limit_ages","decade_transforms","annual_transforms"):
                        if f in pe: self.assertEqual(p[f], pe[f], f"{name}.{f}")
                    for key,bucket in (("major","major_stars"),("minor","minor_stars"),("small","small_stars")):
                        if key in pe:
                            self.assertEqual([s["name"] for s in p[bucket]], pe[key], f"{name}.{key}")
                    if "tags" in pe: self.assertEqual(sorted(p["tags"]), sorted(pe["tags"]))
                    if "major_transforms" in pe:
                        self.assertEqual({s["name"]:s["transform"] for s in p["major_stars"]},
                                         pe["major_transforms"])
                    if "self_transform" in pe:
                        self.assertEqual([[s["star"],s["transform"],s["direction"]]
                                          for s in p["self_transform"]], pe["self_transform"])
                for m in exp.get("missing_contains",[]):
                    self.assertIn(m, chart["completeness"]["missing"])
                for k,v in exp.get("field_states",{}).items():
                    self.assertEqual(chart["completeness"]["field_states"][k], v, k)
                if exp.get("conflicts_nonempty"):
                    self.assertTrue(chart["completeness"]["conflicts"])
                if exp.get("unsupported_nonempty"):
                    self.assertTrue(chart["completeness"]["unsupported"])

if __name__ == "__main__":
    unittest.main()
