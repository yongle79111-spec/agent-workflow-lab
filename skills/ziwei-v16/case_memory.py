#!/usr/bin/env python3
"""V14 授权案例记忆 / 错误归因 / 增量知识积累 / 自主学习闭环（规则见 design.md v14-1）。

默认不存隐私：consent=False 拒绝落盘；consent=True 本地 JSONL 积累且剥离标识字段。
晋升只产提案，永不自动修改正式规则。归因为启发式分类，不宣称准确率。
"""
import json
import re
from pathlib import Path

FEEDBACK = {"符合", "部分符合", "错误", "空泛", "建议有价值", "建议无价值", "无法验证"}
PII_KEYS = ("name", "姓名", "出生", "birth", "电话", "phone", "身份证", "id_card",
            "chart_raw", "命盘原文", "地址", "address", "email", "邮箱")
DIRECTIONS = {"支持", "不利", "混合", "无法确定"}


def _strip_pii(obj):
    if isinstance(obj, dict):
        return {k: _strip_pii(v) for k, v in obj.items()
                if not any(p in str(k).lower() for p in PII_KEYS)}
    if isinstance(obj, list):
        return [_strip_pii(x) for x in obj]
    return obj


TOPICS = {"性格", "事业", "财富", "关系", "迁移", "福德", "健康", "家庭", "学习", "其他"}
PERIOD_RE = re.compile(r"^(本命|大限|流年|流月|\d{4}年|\d{1,3}-\d{1,3}岁)$")
ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
JUDGMENT_FIELDS = {"topic": str, "direction": str, "strength": (int, float),
                   "period": str, "conditional": bool}
SIGNAL_FIELDS = {"input_missing", "premise_overturned", "route_conflict",
                 "counter_ratio_high", "wording_mismatch"}


def _sanitize(rec):
    """受控枚举+格式校验：自由文本一律不落盘，不合规值直接丢弃。"""
    j = rec.get("judgment") if isinstance(rec.get("judgment"), dict) else {}
    sig = rec.get("signals") if isinstance(rec.get("signals"), dict) else {}
    jj = {}
    if isinstance(j.get("topic"), str) and j.get("topic") in TOPICS:
        jj["topic"] = j["topic"]
    if j.get("direction") in DIRECTIONS:
        jj["direction"] = j["direction"]
    if isinstance(j.get("strength"), (int, float)) and not isinstance(j.get("strength"), bool) \
            and 0 <= j["strength"] <= 3:
        jj["strength"] = j["strength"]
    if isinstance(j.get("period"), str) and PERIOD_RE.match(j["period"]):
        jj["period"] = j["period"]
    if isinstance(j.get("conditional"), bool):
        jj["conditional"] = j["conditional"]
    clean = {"case_id": rec.get("case_id") if isinstance(rec.get("case_id"), str)
             and ID_RE.match(rec["case_id"]) else None,
             "feedback": rec.get("feedback") if rec.get("feedback") in FEEDBACK else None,
             "judgment": jj,
             "signals": {k: v for k, v in sig.items()
                         if k in SIGNAL_FIELDS and isinstance(v, bool)}}
    if isinstance(rec.get("signal_id"), str) and ID_RE.match(rec["signal_id"]):
        clean["signal_id"] = rec["signal_id"]
    if isinstance(rec.get("timestamp"), (int, float)) and not isinstance(rec.get("timestamp"), bool):
        clean["timestamp"] = rec["timestamp"]
    return clean


def validate_record(rec):
    if not isinstance(rec, dict):
        return ["record 须为 dict"]
    errs = []
    if not isinstance(rec.get("case_id"), str) or not ID_RE.match(rec.get("case_id") or ""):
        errs.append("case_id 须为匿名编号格式 [A-Za-z0-9_-]{1,64}")
    if not isinstance(rec.get("feedback"), str) or rec.get("feedback") not in FEEDBACK:
        errs.append(f"feedback 须为 {sorted(FEEDBACK)}")
    j = rec.get("judgment") if isinstance(rec.get("judgment"), dict) else {}
    if not isinstance(j.get("direction"), str) or j.get("direction") not in DIRECTIONS:
        errs.append("judgment.direction 不合法（须保留反馈前原始判断）")
    if not isinstance(j.get("topic"), str) or j.get("topic") not in TOPICS:
        errs.append(f"judgment.topic 须为受控枚举 {sorted(TOPICS)}")
    return errs


def store_record(rec, store_path, consent=False):
    """consent=False 拒绝落盘；True 时剥离标识后追加 JSONL。返回结果 dict。"""
    errs = validate_record(rec)
    if errs:
        return {"stored": False, "errors": errs}
    clean = _sanitize(rec)
    if consent is not True:
        return {"stored": False, "reason": "未授权（consent=False），默认不存", "record": clean}
    p = Path(store_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as f:
        f.write(json.dumps(clean, ensure_ascii=False) + "\n")
    return {"stored": True, "path": str(p), "record": clean}


def load_records(store_path):
    p = Path(store_path)
    if not p.exists():
        return []
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


def attribute(rec):
    """偏差归因：返回 [{category, reason}]，符合/无法验证不归因。"""
    fb = rec.get("feedback")
    if fb in ("符合", "无法验证", "建议有价值"):
        return []
    sig = rec.get("signals") or {}
    out = []
    if sig.get("input_missing") or sig.get("premise_overturned"):
        out.append({"category": "输入", "reason": "命盘缺失/前提被推翻，判断建立在不完整输入上"})
    if fb in ("空泛", "建议无价值") or sig.get("wording_mismatch"):
        out.append({"category": "表达", "reason": "方向未必错，但表达空泛/建议无价值/措辞与账本不符"})
    if (sig.get("route_conflict") or sig.get("counter_ratio_high")) and fb == "错误":
        out.append({"category": "权重", "reason": "路线冲突/反证占比高仍强断且方向错，权重/裁决规则待检"})
    if (fb == "错误" and not sig.get("input_missing") and not sig.get("premise_overturned")
            and not sig.get("route_conflict") and not sig.get("counter_ratio_high")):
        out.append({"category": "规则", "reason": "输入完整、无路线冲突仍方向错，规则本身待检"})
    if fb == "部分符合" and not out:
        out.append({"category": "权重", "reason": "部分符合且无其他信号，强度/权重校准待检"})
    return out


class CandidatePool:
    """规则候选池：门槛全满足才 promotable；晋升只产提案不自动改正式规则。
    证据变化使验证失效；rejected 为终态（重新提交须新候选 id）；资格每次重算。"""

    def __init__(self):
        self.candidates = {}
        self.pending_counters = {}  # signal_id -> {case_id: topic}，候选未建先缓存反例

    def add(self, cand_id, description, topic, case_id, is_counterexample=False, defer=False):
        c = self.candidates.setdefault(cand_id, {
            "id": cand_id, "description": description, "cases": {},
            "status": "pool", "validation_pass": None, "validated_fingerprint": None,
            "conflicted_cases": set()})
        if c["status"] in ("rejected", "approved"):
            return self._view(c)  # 终态不接受新证据、不复活
        role = "counter" if is_counterexample else "support"
        if case_id in c["conflicted_cases"]:
            return self._view(c)
        prev = c["cases"].get(case_id)
        if prev is not None:
            if prev != (topic, role):
                del c["cases"][case_id]
                c["conflicted_cases"].add(case_id)
                c["validation_pass"] = None
                c["validated_fingerprint"] = None
                return {**self.evaluate(cand_id), "error": f"case {case_id} 证据矛盾，整案排除"}
            return self._view(c)
        pending = self.pending_counters.pop(cand_id[5:], {}) if role == "support" else {}
        if case_id in pending:
            # 同案例先到反例与支持冲突：整案排除，与同批预检一致
            c["conflicted_cases"].add(case_id)
            pending.pop(case_id)
        else:
            c["cases"][case_id] = (topic, role)
        for pcid, ptopic in pending.items():
            if pcid in c["cases"] and c["cases"][pcid][1] != "counter":
                c["conflicted_cases"].add(pcid); del c["cases"][pcid]
            elif pcid not in c["conflicted_cases"]:
                c["cases"].setdefault(pcid, (ptopic, "counter"))
        c["validation_pass"] = None  # 证据变化，旧验证失效
        c["validated_fingerprint"] = None
        return self._view(c) if defer else self.evaluate(cand_id)

    def mark_conflict(self, signal_id, case_id):
        """同批冲突更新持久状态：删已登记证据与待处理反例、登记冲突、清验证。"""
        self.pending_counters.get(signal_id, {}).pop(case_id, None)
        cid = f"cand-{signal_id}"
        c = self.candidates.get(cid)
        if c is None:
            c = self.candidates[cid] = {
                "id": cid, "description": "冲突标记占位", "cases": {},
                "status": "pool", "validation_pass": None,
                "validated_fingerprint": None, "conflicted_cases": set()}
        if c["status"] in ("rejected", "approved"):
            return self._view(c)  # 终态保护与 add 一致
        c["cases"].pop(case_id, None)
        c["conflicted_cases"].add(case_id)
        c["validation_pass"] = None
        c["validated_fingerprint"] = None
        return self.evaluate(cid)

    def _fingerprint(self, c):
        return tuple(sorted((cid, t, r) for cid, (t, r) in c["cases"].items()))

    def _eligible(self, c):
        sup = [t for t, r in c["cases"].values() if r == "support"]
        ctr = sum(1 for _, r in c["cases"].values() if r == "counter")
        total = len(sup) + ctr
        ctr_ratio = ctr / total if total else 0.0
        return (len(sup) >= 3 and (len(set(sup)) >= 2 or len(sup) >= 5)
                and ctr_ratio < 0.34
                and c["validation_pass"] is True
                and c["validated_fingerprint"] == self._fingerprint(c))

    def evaluate(self, cand_id, validation_pass=None):
        c = self.candidates[cand_id]
        if c["status"] in ("rejected", "approved"):
            return self._view(c)
        if validation_pass is not None:
            if not isinstance(validation_pass, bool):
                return {**self._view(c), "error": "validation_pass 须为布尔值"}
            c["validation_pass"] = validation_pass
            c["validated_fingerprint"] = self._fingerprint(c)
            if c["status"] == "pool":
                c["status"] = "validating"
        sup = sum(1 for _, r in c["cases"].values() if r == "support")
        ctr = sum(1 for _, r in c["cases"].values() if r == "counter")
        total = sup + ctr
        if c["validation_pass"] is False:
            c["status"] = "rejected"  # 仅验证失败进终态；反例占比高只阻断晋升，保证分批一致
        elif self._eligible(c):
            c["status"] = "promotable"
        elif c["status"] == "promotable":
            c["status"] = "validating"  # 资格失效撤回
        return self._view(c)

    def propose(self, cand_id, approved_by=None):
        c = self.candidates[cand_id]
        self.evaluate(cand_id)  # 批准前重算资格
        if c["status"] != "promotable" or not self._eligible(c):
            return {"proposal": None, "reason": f"状态 {c['status']}，未达晋升门槛"}
        if not approved_by:
            return {"proposal": self._view(c), "reason": "待人工批准，未自动修改正式规则"}
        c["status"] = "approved"
        return {"proposal": self._view(c), "approved_by": approved_by,
                "note": "仅标记批准，正式规则修改须走独立变更流程"}

    @staticmethod
    def _view(c):
        sup = sorted(cid for cid, (_, r) in c["cases"].items() if r == "support")
        ctr = sorted(cid for cid, (_, r) in c["cases"].items() if r == "counter")
        topics = sorted({t for t, r in c["cases"].values() if r == "support"})
        return {"id": c["id"], "description": c["description"], "topics": topics,
                "support_cases": sup, "counter_cases": ctr,
                "status": c["status"], "validation_pass": c["validation_pass"]}


def run_cycle(records, pool=None):
    """反馈→归因→候选→门槛评估。两遍处理：先登记全部支持证据，再登记同
    signal_id 的「符合」反例，结果与输入顺序无关。"""
    pool = pool or CandidatePool()
    # 同批矛盾预检：同一 (signal,case) 出现不同主题/角色 → 该案例整批排除（顺序无关）
    seen, conflicted = {}, set()
    for r in records:
        key = (r.get("signal_id"), r.get("case_id"))
        fb = r.get("feedback")
        if fb == "符合":
            role = "counter"
        elif any(a["category"] in ("规则", "权重") for a in attribute(r)):
            role = "support"
        else:
            continue  # 不参与候选的记录不进预检
        val = ((r.get("judgment") or {}).get("topic"), role)
        if key in seen and seen[key] != val:
            conflicted.add(key)
        seen.setdefault(key, val)
    for sid_key, case_key in conflicted:
        if sid_key:
            pool.mark_conflict(sid_key, case_key)
    ledger = [{"case_id": r.get("case_id"), "feedback": r.get("feedback"),
               "attribution": attribute(r), "candidates": []} for r in records]
    for rec, entry in zip(records, ledger):
        sid = rec.get("signal_id")
        if (sid, rec.get("case_id")) in conflicted:
            entry["error"] = "同批矛盾证据，该案例整批排除"
            continue
        for a in entry["attribution"]:
            if a["category"] in ("规则", "权重"):
                cid = f"cand-{sid}" if sid else f"cand-{a['category']}-{rec['judgment']['topic']}"
                entry["candidates"].append(pool.add(
                    cid, f"{a['category']}类偏差复核（signal={sid or '未标注'}）：{a['reason']}",
                    rec["judgment"]["topic"], rec["case_id"], defer=True))
    for rec, entry in zip(records, ledger):
        sid = rec.get("signal_id")
        if (sid, rec.get("case_id")) in conflicted:
            continue
        if rec.get("feedback") == "符合" and sid:
            if f"cand-{sid}" in pool.candidates:
                entry["candidates"].append(pool.add(
                    f"cand-{sid}", pool.candidates[f"cand-{sid}"]["description"],
                    rec["judgment"]["topic"], rec["case_id"], is_counterexample=True, defer=True))
            else:
                pend = pool.pending_counters.setdefault(sid, {})
                if rec["case_id"] in pend and pend[rec["case_id"]] != rec["judgment"]["topic"]:
                    pool.mark_conflict(sid, rec["case_id"])
                else:
                    pend[rec["case_id"]] = rec["judgment"]["topic"]
                entry["candidates"].append({"pending_counter": rec["case_id"], "signal_id": sid})
    for cid in list(pool.candidates):
        pool.evaluate(cid)  # 本批证据聚合完再统一评估/终态转换
    return {"ledger": ledger,
            "pool": [pool._view(c) for c in pool.candidates.values()],
            "note": "闭环不自动修改正式规则；晋升须人工批准"}
