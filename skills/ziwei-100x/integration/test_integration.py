#!/usr/bin/env python3
"""整合端到端回归：Alpha+X4分层+X6入账接口。"""
import os, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import alpha2

SAMPLE = (Path(__file__).resolve().parents[2] / "v16" / "ziwei-v16"
          / "samples" / "native_sample.txt").read_text(encoding="utf-8")


class TestIntegration(unittest.TestCase):
    def test_time_layers_present(self):
        rep = alpha2.run(SAMPLE, age=45, year=2027, topic="事业")
        self.assertEqual(rep["schema_version"], "100x-integration-1")
        self.assertEqual(set(rep["time_layers"]["layers"]),
                         {"本命", "大限", "流年"})
        for v in rep["time_layers"]["layers"].values():
            self.assertIn(v["direction"],
                          {"支持", "不利", "混合/分歧保留", "无法确定"})

    def test_year_missing_degrades_not_fabricate(self):
        rep = alpha2.run(SAMPLE, age=45, year=None, topic="事业")
        layer = rep["time_layers"]["layers"]["流年"]
        self.assertTrue(layer["degraded"] or rep["time_layers"]["degraded"]
                        or layer["direction"] == "无法确定")

    def test_ledger_default_off(self):
        rep = alpha2.run(SAMPLE, age=45, year=2027)
        self.assertFalse(rep["ledger"]["recorded"])

    def test_ledger_consent_gate(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "ledger.jsonl")
            rep = alpha2.run(SAMPLE, age=45, year=2027, ledger_path=p,
                             consent=False, case_id="case-1",
                             hit_condition="一年内岗位变动", valid_until="2028-01-01")
            self.assertFalse(rep["ledger"]["recorded"])
            self.assertFalse(os.path.exists(p))

    def test_ledger_records_with_consent(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "ledger.jsonl")
            rep = alpha2.run(SAMPLE, age=45, year=2027, ledger_path=p,
                             consent=True, case_id="case-1", level="C",
                             hit_condition="一年内岗位变动", valid_until="2028-01-01")
            self.assertIsNotNone(rep["main_judgment"], "固定样例须有主判断")
            self.assertTrue(rep["ledger"]["recorded"])
            self.assertTrue(alpha2.x6ledger.verify_chain(p))

    def test_consent_variants_rejected(self):
        for bad in (False, None, 0, 1, "true"):
            with tempfile.TemporaryDirectory() as d:
                p = os.path.join(d, "ledger.jsonl")
                rep = alpha2.run(SAMPLE, age=45, year=2027, ledger_path=p,
                                 consent=bad, case_id="case-1",
                                 hit_condition="一年内岗位变动",
                                 valid_until="2028-01-01")
                self.assertFalse(rep["ledger"]["recorded"], bad)
                self.assertFalse(os.path.exists(p), bad)

    def test_unknown_topic_x4_degrade_explicit(self):
        rep = alpha2.run(SAMPLE, age=45, year=2027, topic="不存在主题")
        self.assertIn("缺失", rep["time_layers"]["degraded"] or "")

    def test_partial_layers_degrade(self):
        orig = alpha2.x4.analyze
        alpha2.x4.analyze = lambda chart, age=None, year=None: {
            "topics": {"事业": {"fusion": {"layers": {
                "本命": {"direction": "支持", "support": 1, "counter": 0,
                         "conflict": None, "degraded": []}},
                "cross_layer": []}}}, "degraded": None, "note": ""}
        try:
            rep = alpha2.run(SAMPLE, age=45, year=2027, topic="事业")
        finally:
            alpha2.x4.analyze = orig
        self.assertIn("分层不全", rep["time_layers"]["degraded"] or "")

    def test_alpha_fields_intact(self):
        rep = alpha2.run(SAMPLE, age=45, year=2027)
        for k in ("geju_hits", "conclusion_grades", "feature_rarity",
                  "counterfactual", "actions", "conflicts"):
            self.assertIn(k, rep)


if __name__ == "__main__":
    unittest.main(verbosity=2)
