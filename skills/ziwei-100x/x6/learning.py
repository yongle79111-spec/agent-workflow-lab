"""X6 自动学习（研究环境）：候选规则发现 + 候选权重调整 + 晋升门。

纪律：
- 只在研究环境产出候选与提案，永不自动改写正式规则/权重。
- 候选发现：特征在命中/未命中案例中的条件频率差，须达最小样本与效应门槛；
  少量反馈不触发（默认每侧 ≥5、总案例 ≥20）。
- 权重调整：贝叶斯平滑的对数几率增量，单步封顶，产出候选权重表供对照。
- 晋升门：候选须在独立数据（与发现集 case_id 不重叠）上复现效应方向，
  且经人工批准才生成正式更新提案；提案含回滚快照（旧权重全表）。
- 错误归因分布随提案输出，输入/规则/权重/表达四类（沿 V14）。
"""
import math
from collections import Counter, defaultdict

MIN_TOTAL = 20
MIN_SIDE = 5
MIN_EFFECT = 0.25          # 命中率差（特征有 vs 无）
MAX_STEP = 0.3             # 单步权重增量封顶（对数几率）
ERROR_SOURCES = ("输入", "规则", "权重", "表达")


def _dedupe(cases):
    """独立样本单位=case_id：同案例多预测只计一次（取首条），防重复撑门槛。"""
    seen, out = set(), []
    for c in cases:
        if c["case_id"] not in seen:
            seen.add(c["case_id"]); out.append(c)
    return out


def discover_candidates(cases, min_total=MIN_TOTAL, min_side=MIN_SIDE, min_effect=MIN_EFFECT):
    """cases: [{case_id, topic, features, hit}]。返回候选列表（按效应降序）。"""
    cases = _dedupe(cases)
    if len(cases) < min_total:
        return {"status": "insufficient", "total": len(cases), "min_total": min_total, "candidates": []}
    feat_cases = defaultdict(list)
    for c in cases:
        for f in set(c["features"]):
            feat_cases[f].append(c)
    cands = []
    base_rate = sum(c["hit"] for c in cases) / len(cases)
    for f, cs in feat_cases.items():
        rest = [c for c in cases if f not in c["features"]]
        if len(cs) < min_side or len(rest) < min_side:
            continue
        rate_with = sum(c["hit"] for c in cs) / len(cs)
        rate_without = sum(c["hit"] for c in rest) / len(rest)
        effect = rate_with - rate_without
        if abs(effect) >= min_effect:
            cands.append({"feature": f, "n_with": len(cs), "n_without": len(rest),
                          "rate_with": round(rate_with, 4), "rate_without": round(rate_without, 4),
                          "effect": round(effect, 4),
                          "case_ids": sorted(c["case_id"] for c in cs),
                          "discovery_case_ids": sorted(c["case_id"] for c in cases)})
    cands.sort(key=lambda x: -abs(x["effect"]))
    return {"status": "ok", "total": len(cases), "base_rate": round(base_rate, 4), "candidates": cands}


def propose_weights(cases, current_weights, candidates=None):
    """研究环境候选权重：平滑对数几率增量封顶。不修改入参。"""
    disc = discover_candidates(cases) if candidates is None else {"candidates": candidates}
    new = dict(current_weights)
    changes = []
    for cand in disc["candidates"]:
        f = cand["feature"]
        # 拉普拉斯平滑后的对数几率差
        a = cand["rate_with"] * cand["n_with"] + 1
        b = cand["n_with"] - cand["rate_with"] * cand["n_with"] + 1
        c_ = cand["rate_without"] * cand["n_without"] + 1
        d = cand["n_without"] - cand["rate_without"] * cand["n_without"] + 1
        delta = math.log((a / b) / (c_ / d))
        delta = max(-MAX_STEP, min(MAX_STEP, delta))
        old = new.get(f, 0.0)
        new[f] = round(old + delta, 4)
        changes.append({"feature": f, "old": old, "new": new[f], "delta": round(delta, 4),
                        "effect": cand["effect"]})
    return {"candidate_weights": new, "changes": changes,
            "note": "研究环境候选，未生效；晋升须独立数据复现+人工批准"}


def promotion_gate(candidate, discovery_case_ids, validation_cases):
    """独立数据复现检查：验证集与发现集 case_id 零重叠，效应同向且达半门槛。"""
    validation_cases = _dedupe(validation_cases)
    # 强制并入候选内完整发现集，外部传旧 case_ids 也无法绕过独立性
    full_discovery = set(discovery_case_ids) | set(candidate.get("discovery_case_ids", []))
    overlap = full_discovery & {c["case_id"] for c in validation_cases}
    if overlap:
        return {"pass": False, "reason": f"验证集与发现集重叠 {len(overlap)} 例，非独立数据"}
    f = candidate["feature"]
    with_ = [c for c in validation_cases if f in c["features"]]
    without = [c for c in validation_cases if f not in c["features"]]
    if len(with_) < MIN_SIDE or len(without) < MIN_SIDE:
        return {"pass": False, "reason": "独立验证样本不足", "n_with": len(with_), "n_without": len(without)}
    effect = sum(c["hit"] for c in with_) / len(with_) - sum(c["hit"] for c in without) / len(without)
    same_dir = (effect > 0) == (candidate["effect"] > 0)
    ok = same_dir and abs(effect) >= MIN_EFFECT / 2
    return {"pass": ok, "feature": f, "validation_effect": round(effect, 4),
            "reason": "独立复现通过，仍须人工批准" if ok else "独立数据未复现效应"}


def make_promotion_proposal(current_weights, candidate_weights, gate_results, cases, approved_by=None):
    """生成正式更新提案（含回滚快照）。每项权重变更须有对应特征的通过门结果绑定，
    未验证变更一律拒绝；未人工批准或门未过，提案状态为 blocked。"""
    changed = {k for k in set(current_weights) | set(candidate_weights)
               if current_weights.get(k, 0.0) != candidate_weights.get(k, 0.0)}
    passed = {g.get("feature") for g in gate_results if g.get("pass")}
    unbound = changed - passed
    gates_ok = bool(changed) and not unbound
    errors = Counter(c.get("error_source") for c in cases if not c["hit"] and c.get("error_source"))
    return {"status": "ready_for_apply" if (gates_ok and approved_by) else "blocked",
            "gates_pass": gates_ok, "unbound_changes": sorted(unbound), "approved_by": approved_by,
            "rollback_snapshot": dict(current_weights),
            "proposed_weights": dict(candidate_weights),
            "error_distribution": {k: errors.get(k, 0) for k in ERROR_SOURCES},
            "apply_note": "应用时先存 rollback_snapshot 为上一版本；回滚=恢复快照全表"}


def rollback(proposal):
    return dict(proposal["rollback_snapshot"])
