import unittest
from prototype import (weighted_similarity, diff_analysis, counterfactual,
                       coverage_filter, idf_from_feature_freq, FeedbackLedger, idf_weights)

A = {"紫微@命宫", "武曲化禄", "空宫@疾厄宫", "天府@财帛宫"}
B = {"紫微@命宫", "太阳化忌", "空宫@疾厄宫", "天府@财帛宫"}

class TestX3(unittest.TestCase):
    def test_weighted_beats_bare_jaccard_on_key_feature(self):
        # 仅空宫相同 vs 仅命宫主星相同：加权后后者应明显更高
        s_empty = weighted_similarity({"空宫@疾厄宫", "武曲化禄"}, {"空宫@疾厄宫", "太阳化忌"})
        s_ming = weighted_similarity({"紫微@命宫", "武曲化禄"}, {"紫微@命宫", "太阳化忌"})
        self.assertGreater(s_ming, s_empty)
    def test_identical_is_one(self):
        self.assertEqual(weighted_similarity(A, A), 1.0)
    def test_idf_rare_feature_weighs_more(self):
        corpus = [A, B, {"紫微@命宫"}, {"紫微@命宫"}, {"紫微@命宫"}]
        idf = idf_weights(corpus)
        self.assertGreater(idf["武曲化禄"], idf["紫微@命宫"])
    def test_diff_ranks_transform_first(self):
        d = diff_analysis(A, B)
        self.assertEqual(d["only_a"][0][0], "武曲化禄")
        self.assertIn("紫微@命宫", d["shared"])
    def test_counterfactual_necessary_support(self):
        def conclude(keys):
            out = set()
            if "紫微@命宫" in keys and "武曲化禄" in keys: out.add("格局X成立")
            if "空宫@疾厄宫" in keys: out.add("疾厄空宫")
            return out
        r = counterfactual(A, conclude)
        self.assertEqual(sorted(r["necessary_support"]["格局X成立"]), ["武曲化禄", "紫微@命宫"])
    def test_coverage_filter_downgrades_generic(self):
        out = coverage_filter([("性格外柔内刚", 78.0), ("某稀有格局", 3.2)])
        self.assertEqual(out[0]["level"], "downgrade")
        self.assertEqual(out[1]["level"], "keep")
    def test_ledger_freeze_and_no_rejudge(self):
        led = FeedbackLedger()
        h = led.freeze("case-001", "跳槽?", "适合动", "6个月内换岗", "2027-07-01", "v16")
        led.settle(h, "hit", {"fit": 5, "event_accurate": 1})
        with self.assertRaises(AssertionError):
            led.settle(h, "miss", {})
        self.assertEqual(led.stats()["settled"], 1)

    def test_full_idf_transform_key_aligned(self):
        from pathlib import Path
        db = Path(__file__).resolve().parent.parent / "x1" / "full" / "renhuai_full.duckdb"
        if not db.exists():
            self.skipTest("全库缺失")
        idf = idf_from_feature_freq(db)
        self.assertIn("太阳化忌", idf)  # 业务键无宫位，须汇总对齐
        self.assertNotEqual(idf["太阳化忌"], 1.0)
        sim = weighted_similarity({"太阳化忌"}, {"太阳化忌"}, idf)
        self.assertEqual(sim, 1.0)

if __name__ == "__main__":
    unittest.main()
