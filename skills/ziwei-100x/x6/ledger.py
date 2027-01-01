"""X6 授权案例账本：持续运行机制。

纪律：
- consent 严格 True 才落盘；只存匿名 case_id 与结构化字段，不存身份信息/自由文本原文。
- 追加式哈希链：每条记录含 prev_hash，事后改判/删行可检出（本地账本防误改与自欺，
  不构成第三方时间戳证明，声明口径与 X3 一致）。
- 预判冻结：命中条件/有效期/规则版本在记录时定死，结算只能追加 result 事件，不可改判。
- 六指标分离：贴切/易懂/新信息/愿付费/事件准确/建议有效，逐指标独立分母。
- 过期未结算保留在分母（expired 计数），不删行缩分母。
- 数据等级标注：S/A 才计入真实反馈统计；B/C/D 记录但隔离统计，永不冒充真实验证。
"""
import json, os, hashlib, uuid, datetime, re

METRICS = ["贴切", "易懂", "新信息", "愿付费", "事件准确", "建议有效"]
LEVELS = {"S", "A", "B", "C", "D"}
REAL_LEVELS = {"S", "A"}
ALLOWED_FIELDS = {"case_id", "level", "topic", "statement", "hit_condition",
                  "valid_until", "rule_version", "features"}


def _hash(payload):
    return hashlib.sha256(json.dumps(payload, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def _load(path):
    if not os.path.exists(path):
        return []
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]


def _append(path, entry):
    rows = _load(path)
    entry["seq"] = len(rows)
    entry["prev_hash"] = rows[-1]["entry_hash"] if rows else "GENESIS"
    entry["entry_hash"] = _hash({k: v for k, v in entry.items() if k != "entry_hash"})
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry


def record_prediction(path, consent, case_id, level, topic, statement,
                      hit_condition, valid_until, rule_version, features=None):
    """记录事前预判。consent 非严格 True 直接拒绝落盘。"""
    if consent is not True:
        raise PermissionError("未获授权（consent 须严格 True），拒绝落盘")
    if level not in LEVELS:
        raise ValueError(f"数据等级须为 {sorted(LEVELS)}")
    if not hit_condition or not valid_until:
        raise ValueError("无判定标准/有效期拒绝入队（借 ziwei-analyze 骨架）")
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,32}", case_id or "") or re.fullmatch(r"\d+", case_id or ""):
        raise ValueError("case_id 须为匿名标识（字母数字_-，≤32），拒绝身份信息落盘")
    if topic not in {"事业","婚姻","性格","家庭","人际","财富","健康","其他"}:
        raise ValueError("topic 须为受控枚举")
    for name, txt in (("statement", statement), ("hit_condition", hit_condition)):
        if not isinstance(txt, str) or not (1 <= len(txt) <= 200):
            raise ValueError(f"{name} 须为 1-200 字结构化短句")
        if re.search(r"\d{11}|\d{17}[\dXx]|@|https?://", txt):
            raise ValueError(f"{name} 含疑似身份信息（电话/证件/邮箱/链接），拒绝落盘")
    for f in (features or []):
        if not re.fullmatch(r"[\u4e00-\u9fffA-Za-z0-9+@]{1,20}", f) or re.fullmatch(r"\d+", f):
            raise ValueError(f"特征格式非法: {f}")
    if not re.fullmatch(r"[A-Za-z0-9._-]{1,32}", rule_version or ""):
        raise ValueError("rule_version 格式非法")
    try:
        valid_until = datetime.date.fromisoformat(valid_until).isoformat()
    except (ValueError, TypeError):
        raise ValueError("valid_until 须为 YYYY-MM-DD 日期")
    entry = {"kind": "prediction", "prediction_id": uuid.uuid4().hex[:12],
             "case_id": case_id, "level": level, "topic": topic,
             "statement": statement, "hit_condition": hit_condition,
             "valid_until": valid_until, "rule_version": rule_version,
             "features": sorted(features or []),
             "recorded_at": datetime.datetime.now().isoformat(timespec="seconds")}
    return _append(path, entry)


def record_result(path, prediction_id, hit, metrics, error_source=None):
    """追加结算事件。已结算不可改判；指标逐项 bool/None。"""
    if not isinstance(hit, bool):
        raise ValueError("hit 必须为 bool")
    if error_source is not None and error_source not in ("输入", "规则", "权重", "表达"):
        raise ValueError("error_source 须为 输入/规则/权重/表达 枚举")
    clean = {}
    for m in METRICS:
        v = (metrics or {}).get(m)
        if v is not None and not isinstance(v, bool):
            raise ValueError(f"指标 {m} 必须为 bool 或 None")
        clean[m] = v
    rows = _load(path)
    preds = {r["prediction_id"]: r for r in rows if r["kind"] == "prediction"}
    if prediction_id not in preds:
        raise KeyError(prediction_id)
    if any(r["kind"] == "result" and r["prediction_id"] == prediction_id for r in rows):
        raise ValueError("已结算不可改判")
    return _append(path, {"kind": "result", "prediction_id": prediction_id,
                          "hit": hit, "metrics": clean, "error_source": error_source,
                          "recorded_at": datetime.datetime.now().isoformat(timespec="seconds")})


def verify_chain(path):
    rows = _load(path)
    prev = "GENESIS"
    for i, r in enumerate(rows):
        if r.get("seq") != i or r.get("prev_hash") != prev:
            return {"ok": False, "broken_at": i}
        if r.get("entry_hash") != _hash({k: v for k, v in r.items() if k != "entry_hash"}):
            return {"ok": False, "broken_at": i}
        prev = r["entry_hash"]
    return {"ok": True, "entries": len(rows)}


def summary(path, today=None):
    """六指标分离统计。真实反馈只计 S/A；B/C/D 单列隔离。过期未结算保留分母。"""
    today = today or datetime.date.today().isoformat()
    rows = _load(path)
    preds = {r["prediction_id"]: r for r in rows if r["kind"] == "prediction"}
    results = {r["prediction_id"]: r for r in rows if r["kind"] == "result"}
    out = {}
    for label, levels in (("real_SA", REAL_LEVELS), ("non_real_BCD", LEVELS - REAL_LEVELS)):
        ids = [pid for pid, p in preds.items() if p["level"] in levels]
        done = [pid for pid in ids if pid in results]
        expired = [pid for pid in ids if pid not in results and preds[pid]["valid_until"] < today]
        seg = {"total": len(ids), "resolved": len(done), "expired_unresolved": len(expired),
               "hit": sum(1 for pid in done if results[pid]["hit"]),
               "hit_denominator": len(done) + len(expired)}
        for m in METRICS:
            vals = [results[pid]["metrics"].get(m) for pid in done]
            vals = [v for v in vals if v is not None]
            seg[m] = {"true": sum(vals), "denominator": len(vals)}
        out[label] = seg
    out["chain"] = verify_chain(path)
    return out


def resolved_cases(path, levels=REAL_LEVELS):
    """供 learning.py 使用：已结算案例（特征+命中+主题），默认仅真实等级。"""
    rows = _load(path)
    preds = {r["prediction_id"]: r for r in rows if r["kind"] == "prediction"}
    out = []
    for r in rows:
        if r["kind"] == "result" and preds[r["prediction_id"]]["level"] in levels:
            p = preds[r["prediction_id"]]
            out.append({"case_id": p["case_id"], "topic": p["topic"],
                        "features": p["features"], "hit": r["hit"],
                        "error_source": r.get("error_source"),
                        "rule_version": p["rule_version"]})
    return out
