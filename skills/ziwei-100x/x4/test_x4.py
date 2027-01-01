#!/usr/bin/env python3
import importlib.util
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../v16/ziwei-v16"))
import parser  # noqa: E402

spec = importlib.util.spec_from_file_location("x4", os.path.join(HERE, "engine.py"))
x4 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(x4)

CHART = parser.parse(open(os.path.join(
    HERE, "../../v16/ziwei-v16/samples/native_sample.txt"), encoding="utf-8").read())


def layer_evidence(result, topic, layer):
    out = []
    for j in result["topics"][topic]["judgments"]:
        if j["layer"] == layer:
            out += j["evidence"] + j["counter_evidence"]
    return out


class TestX4(unittest.TestCase):
    def test_annual_transforms_enter_evidence(self):
        # 流年四化真进证据：不同年份流年层证据不同（V16 缺陷修复验证）
        ev = {}
        for year in range(2024, 2034):
            r = x4.analyze(CHART, age=45, year=year)
            ev[year] = tuple(sorted(
                e for t in r["topics"] for e in layer_evidence(r, t, "流年")))
        self.assertTrue(any(ev.values()), "流年层证据不应全空")
        import re
        stripped = {tuple(sorted(re.sub(r"流年\d+\S干", "流年", e) for e in v))
                    for v in ev.values()}
        self.assertGreater(len(stripped), 5, "去年份标签后换年仍应改变四化证据")
        self.assertTrue(all("流年" in e for v in ev.values() for e in v))

    def test_decade_transforms_enter_evidence(self):
        r = x4.analyze(CHART, age=45, year=2027)
        ev = [e for t in r["topics"] for e in layer_evidence(r, t, "大限")]
        self.assertTrue(ev and all(e.startswith("大限") for e in ev))

    def test_missing_year_degrades_not_fabricates(self):
        r = x4.analyze(CHART, age=45, year=None)
        for t in r["topics"]:
            self.assertEqual(layer_evidence(r, t, "流年"), [])
            self.assertEqual(
                r["topics"][t]["fusion"]["layers"]["流年"]["direction"], "无法确定")

    def test_same_provenance_evidence_deduped(self):
        # v16 与 sanhe 同源同证据只计一次：融合 support 不超过单份最大权重
        j1 = x4._judgment("v16", "事业", "官禄宫", "本命", 2, 0, ["紫微庙 +2.00"], [])
        j2 = x4._judgment("sanhe", "事业", "官禄宫", "本命", 2, 0, ["紫微庙 +2.00"], [])
        f = x4.fuse([j1, j2])["layers"]["本命"]
        self.assertAlmostEqual(f["support"], 2.0)  # 不是 2+1.6

    def test_independent_provenance_counts_separately(self):
        j1 = x4._judgment("v16", "事业", "官禄宫", "本命", 2, 0, ["紫微庙 +2.00"], [])
        j2 = x4._judgment("geju_x2", "事业", "官禄宫", "本命", 2, 0, ["格局紫府成立 +2.00"], [])
        f = x4.fuse([j1, j2])["layers"]["本命"]
        self.assertAlmostEqual(f["support"], 2.0 + 2.0 * 0.9)

    def test_conflict_retained_not_voted(self):
        # 两弱同源支持 vs 一强独立不利：不按票数，冲突保留
        js = [x4._judgment("v16", "事业", "官禄宫", "本命", 0.6, 0, ["甲 +0.60"], []),
              x4._judgment("sanhe", "事业", "官禄宫", "本命", 0.6, 0, ["乙 +0.60"], []),
              x4._judgment("geju_x2", "事业", "官禄宫", "本命", 0, 3, [], ["格局破格 -3.00"])]
        f = x4.fuse(js)["layers"]["本命"]
        self.assertEqual(f["direction"], "混合/分歧保留")
        self.assertIsNotNone(f["conflict"])

    def test_cross_layer_difference_not_cancelled(self):
        js = [x4._judgment("feixing", "事业", "官禄宫", "本命", 3, 0, ["生年化禄 +3.00"], []),
              x4._judgment("feixing", "事业", "官禄宫", "流年", 0, 3, [], ["流年化忌 -3.00"])]
        f = x4.fuse(js)
        self.assertEqual(f["layers"]["本命"]["direction"], "支持")
        self.assertEqual(f["layers"]["流年"]["direction"], "不利")
        self.assertEqual(len(f["cross_layer"]), 1)

    def test_four_sources_present(self):
        r = x4.analyze(CHART, age=45, year=2027)
        sources = {j["source"] for j in r["topics"]["事业"]["judgments"]}
        self.assertEqual(sources, {"v16", "sanhe", "feixing", "geju_x2"})


    def test_evidence_key_no_false_merge(self):
        js = [x4._judgment("v16", "事业", "官禄宫", "本命", 1, 0, ["太阳 庙"], []),
              x4._judgment("sanhe", "事业", "官禄宫", "本命", 1, 0, ["太阳 陷"], [])]
        f = x4.fuse(js)["layers"]["本命"]
        self.assertEqual(len(f["evidence"]), 2)

    def test_same_pattern_cross_provenance_deduped(self):
        js = [x4._judgment("v16", "事业", "官禄宫", "本命", 1, 0, ["格局紫府成立 +1.00"], []),
              x4._judgment("geju_x2", "事业", "官禄宫", "本命", 1, 0, ["格局紫府成立 +1.00"], [])]
        f = x4.fuse(js)["layers"]["本命"]
        self.assertAlmostEqual(f["support"], 1.0)

    def test_decade_annual_cross_layer(self):
        js = [x4._judgment("feixing", "事业", "官禄宫", "大限", 3, 0, ["大限化禄 +3.00"], []),
              x4._judgment("feixing", "事业", "官禄宫", "流年", 0, 3, [], ["流年化忌 -3.00"])]
        f = x4.fuse(js)
        self.assertTrue(any(c["layers"] == ["大限", "流年"] for c in f["cross_layer"]))


    def test_landing_missing_degrades(self):
        import copy
        chart = copy.deepcopy(CHART)
        facts = x4.v12rules.compute(chart, age=45, year=2027)
        for bad in ({}, {"lu": {"transform": "禄", "star": "x"}},
                    {"lu": {"transform": "禄", "star": "x", "palace": None}}):
            facts["annual"] = dict(facts["annual"], transform_landings=bad)
            j = x4.feixing_layer(chart, facts, "事业", "官禄宫", "流年")
            self.assertIsNotNone(j["degraded"], bad)


if __name__ == "__main__":
    unittest.main()
