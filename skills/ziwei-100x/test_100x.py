import os, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from features import chart_features, feature_keys
from sample_db import gen_sample, build_db, rarity
from geju import evaluate
from similar import similarity, nearest, counterfactual, statement_coverage
import feedback

FEAT = {"star_palace": {"紫微": "命宫", "天府": "命宫", "太阳": "官禄宫", "武曲": "田宅宫"},
        "palace_stars": {"命宫": ["紫微", "天府"], "官禄宫": ["太阳"], "田宅宫": ["武曲"]},
        "transforms": {"太阳": "忌", "武曲": "科"}, "wuxingju": "木三局"}

class T(unittest.TestCase):
    def test_features(self):
        self.assertIn("天府+紫微@命宫", feature_keys(FEAT))
    def test_geju(self):
        names = {h["pattern"] for h in evaluate(FEAT)}
        self.assertIn("紫府同宫", names); self.assertIn("太阳化忌", names)
    def test_sample_rarity(self):
        rows = gen_sample(2000)
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "s.duckdb"); build_db(rows, p)
            r = rarity(p, "紫微@命宫")
            self.assertEqual(r["total"], 2000); self.assertTrue(0 < r["pct"] < 20)
    def test_missing_vs_empty(self):
        from features import chart_features
        self.assertEqual(len(chart_features({})["missing_palaces"]), 12)
        self.assertIsNone(similarity({"missing_palaces": ["命宫"], "star_palace": {}, "palace_stars": {}, "transforms": {}}, FEAT))
    def test_similarity(self):
        self.assertEqual(similarity(FEAT, FEAT), 1.0)
        rows = gen_sample(500)
        self.assertEqual(len(nearest(FEAT, rows, 3)), 3)
    def test_counterfactual(self):
        cf = counterfactual(FEAT)
        self.assertTrue(any("太阳化忌" in c["lost"] for c in cf["changes"]))
    def test_coverage(self):
        c = statement_coverage(gen_sample(1000), "财官双美")
        self.assertTrue(0 <= c["pct"] <= 100)
    def test_feedback(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "ledger.jsonl")
            e = feedback.record_prediction(p, "C1", "事业变动", "12个月内换岗", "2027-12-31", "v16")
            feedback.record_result(p, e["prediction_id"], True, {"贴切": True, "事件准确": True})
            s = feedback.summary(p)
            self.assertEqual(s["resolved"], 1)
            self.assertEqual(s["事件准确"], {"true": 1, "denominator": 1})
            self.assertEqual(s["愿付费"], {"true": 0, "denominator": 0})
            with self.assertRaises(ValueError):
                feedback.record_result(p, e["prediction_id"], "true", {})

if __name__ == "__main__":
    unittest.main()
