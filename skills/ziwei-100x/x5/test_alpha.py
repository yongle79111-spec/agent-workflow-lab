import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import alpha

SAMPLE = (Path(__file__).resolve().parent.parent.parent
          / "v16" / "ziwei-v16" / "samples" / "native_sample.txt")


class TestAlpha(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rep = alpha.run(SAMPLE.read_text(encoding="utf-8"), age=45)

    def test_main_judgment_or_degraded(self):
        self.assertTrue(self.rep["main_judgment"] or self.rep["degraded"])

    def test_rarity_present(self):
        self.assertTrue(self.rep["feature_rarity"])
        for v in self.rep["feature_rarity"].values():
            self.assertEqual(v["total"], 518400)
            self.assertTrue(v["pct"] is None or 0 <= v["pct"] <= 100)

    def test_geju_and_grades(self):
        self.assertIsInstance(self.rep["geju_hits"], list)
        for g in self.rep["conclusion_grades"]:
            self.assertIn(g["level"], ("keep", "downgrade"))

    def test_actions_have_verify_exit(self):
        for a in self.rep["actions"]:
            self.assertTrue(a["verify"] and a["exit"] and a["condition"])

    def test_render_no_placeholder(self):
        md = alpha.render_markdown(self.rep)
        self.assertNotIn("依据：", md)
        self.assertIn("值得观察", md) if self.rep["actions"] else None

    def test_transform_rarity_not_false_zero(self):
        # 四化键经宫位翻译后应命中全库，不得报 0% 假稀有
        for k, v in self.rep["feature_rarity"].items():
            if "化" in k and "@" not in k:
                self.assertTrue(v["known"], k)
                self.assertGreater(v["pct"], 0, k)

    def test_unknown_feature_not_zero(self):
        r, _ = alpha.rarity_map(["不存在星@命宫"])
        self.assertIsNone(r["不存在星@命宫"]["pct"])
        self.assertFalse(r["不存在星@命宫"]["known"])

    def test_missing_chart_degrades(self):
        rep = alpha.run("命宫：紫微", topic="事业")
        self.assertIn("degraded", rep)


if __name__ == "__main__":
    unittest.main()
