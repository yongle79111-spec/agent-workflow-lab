import os, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledger, learning


def synth_cases(n=40, prefix="c"):
    cases = []
    for i in range(n):
        has = i % 2 == 0
        hit = (i % 5 != 4) if has else (i % 5 == 0)
        cases.append({"case_id": f"{prefix}{i}", "topic": "事业",
                      "features": ["紫微@命宫"] if has else ["天同@命宫"],
                      "hit": hit, "error_source": None if hit else "权重"})
    return cases


class LedgerTest(unittest.TestCase):
    def setUp(self):
        self.path = os.path.join(tempfile.mkdtemp(), "ledger.jsonl")

    def rec(self, level="A", valid="2099-01-01"):
        return ledger.record_prediction(self.path, True, "case1", level, "事业",
                                        "适合提前参与取舍", "半年内被邀评审", valid, "v16")

    def test_consent_strict(self):
        with self.assertRaises(PermissionError):
            ledger.record_prediction(self.path, "yes", "c", "A", "事业", "s", "h", "2099-01-01", "v16")
        self.assertFalse(os.path.exists(self.path))

    def test_no_criterion_rejected(self):
        with self.assertRaises(ValueError):
            ledger.record_prediction(self.path, True, "c", "A", "事业", "s", "", "2099-01-01", "v16")

    def test_six_metrics_separated_and_no_rejudge(self):
        e = self.rec()
        ledger.record_result(self.path, e["prediction_id"], True,
                             {"贴切": True, "易懂": True, "事件准确": None})
        with self.assertRaises(ValueError):
            ledger.record_result(self.path, e["prediction_id"], False, {})
        s = ledger.summary(self.path)["real_SA"]
        self.assertEqual(s["贴切"], {"true": 1, "denominator": 1})
        self.assertEqual(s["事件准确"], {"true": 0, "denominator": 0})
        self.assertEqual(s["hit"], 1)

    def test_expired_keeps_denominator_and_bcd_isolated(self):
        self.rec(valid="2020-01-01")
        e2 = self.rec(level="C")
        ledger.record_result(self.path, e2["prediction_id"], True, {"贴切": True})
        out = ledger.summary(self.path, today="2027-01-01")
        self.assertEqual(out["real_SA"]["expired_unresolved"], 1)
        self.assertEqual(out["real_SA"]["hit_denominator"], 1)
        self.assertEqual(out["real_SA"]["hit"], 0)
        self.assertEqual(out["non_real_BCD"]["hit"], 1)

    def test_chain_tamper_detected(self):
        e = self.rec()
        ledger.record_result(self.path, e["prediction_id"], True, {})
        self.assertTrue(ledger.verify_chain(self.path)["ok"])
        lines = open(self.path, encoding="utf-8").read().replace('"hit": true', '"hit": false')
        open(self.path, "w", encoding="utf-8").write(lines)
        self.assertFalse(ledger.verify_chain(self.path)["ok"])


class LearningTest(unittest.TestCase):
    def test_insufficient_feedback_no_candidates(self):
        out = learning.discover_candidates(synth_cases(10))
        self.assertEqual(out["status"], "insufficient")

    def test_discover_and_propose_capped(self):
        cases = synth_cases(40)
        disc = learning.discover_candidates(cases)
        self.assertTrue(any(c["feature"] == "紫微@命宫" for c in disc["candidates"]))
        cur = {"紫微@命宫": 1.0}
        prop = learning.propose_weights(cases, cur)
        self.assertEqual(cur, {"紫微@命宫": 1.0})  # 入参不被修改
        for ch in prop["changes"]:
            self.assertLessEqual(abs(ch["delta"]), learning.MAX_STEP)

    def test_promotion_gate_independence(self):
        cases = synth_cases(40)
        cand = learning.discover_candidates(cases)["candidates"][0]
        overlap = learning.promotion_gate(cand, cand["case_ids"], cases)
        self.assertFalse(overlap["pass"])
        fresh = synth_cases(40, prefix="v")
        gate = learning.promotion_gate(cand, cand["discovery_case_ids"], fresh)
        # 对照组案例混入验证集也须被零重叠拦截
        ctrl = [c for c in cases if c["case_id"] not in cand["case_ids"]][:3]
        self.assertFalse(learning.promotion_gate(cand, cand["discovery_case_ids"], ctrl)["pass"])
        self.assertTrue(gate["pass"], gate)

    def test_proposal_blocked_without_approval_and_rollback(self):
        cur = {"紫微@命宫": 1.0}
        prop = learning.make_promotion_proposal(cur, {"紫微@命宫": 1.3},
                                                [{"pass": True, "feature": "紫微@命宫"}], synth_cases(40))
        self.assertEqual(prop["status"], "blocked")
        prop2 = learning.make_promotion_proposal(cur, {"紫微@命宫": 1.3},
                                                 [{"pass": True, "feature": "紫微@命宫"}], synth_cases(40), approved_by="user")
        self.assertEqual(prop2["status"], "ready_for_apply")
        self.assertEqual(learning.rollback(prop2), cur)
        self.assertEqual(prop2["error_distribution"]["权重"], sum(1 for c in synth_cases(40) if not c["hit"]))


if __name__ == "__main__":
    unittest.main()


class HardeningTest(unittest.TestCase):
    def setUp(self):
        self.path = os.path.join(tempfile.mkdtemp(), "ledger.jsonl")

    def test_identity_and_bad_date_rejected(self):
        for kw in (dict(case_id="张三13800138000"), dict(valid_until="9999"),
                   dict(statement="联系13800138000")):
            args = dict(consent=True, case_id="c1", level="A", topic="事业",
                        statement="s", hit_condition="h", valid_until="2099-01-01", rule_version="v16")
            args.update(kw)
            with self.assertRaises(ValueError):
                ledger.record_prediction(self.path, **args)

    def test_duplicate_cases_do_not_pass_threshold(self):
        dup = synth_cases(10) * 4
        self.assertEqual(learning.discover_candidates(dup)["status"], "insufficient")

    def test_unbound_change_blocked(self):
        prop = learning.make_promotion_proposal({"a": 1.0}, {"a": 1.2, "b": 0.5},
            [{"pass": True, "feature": "a"}], synth_cases(40), approved_by="user")
        self.assertEqual(prop["status"], "blocked")
        self.assertEqual(prop["unbound_changes"], ["b"])


class Hardening2Test(unittest.TestCase):
    def test_digit_identity_rejected(self):
        path = os.path.join(tempfile.mkdtemp(), "l.jsonl")
        for kw in (dict(case_id="13800138000"), dict(features=["13800138000"]),
                   dict(rule_version="张三 13800138000")):
            args = dict(consent=True, case_id="c1", level="A", topic="事业", statement="s",
                        hit_condition="h", valid_until="2099-01-01", rule_version="v16")
            args.update(kw)
            with self.assertRaises(ValueError):
                ledger.record_prediction(path, **args)

    def test_gate_forces_full_discovery(self):
        cases = synth_cases(40)
        cand = learning.discover_candidates(cases)["candidates"][0]
        ctrl = [c for c in cases if c["case_id"] not in cand["case_ids"]]
        self.assertFalse(learning.promotion_gate(cand, cand["case_ids"], ctrl)["pass"])

    def test_duplicate_features_not_counted(self):
        cases = [{"case_id": "a0", "topic": "事业", "features": ["F"] * 5, "hit": True}]
        cases += [{"case_id": f"b{i}", "topic": "事业", "features": [], "hit": False} for i in range(19)]
        out = learning.discover_candidates(cases)
        self.assertFalse(any(c["feature"] == "F" for c in out["candidates"]))
