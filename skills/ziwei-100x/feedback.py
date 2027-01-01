"""X6 预览：反馈记录原型（本地可修改账本，哈希仅防误改不证明事前冻结）。六指标分离、逐指标分母。"""
import json, os, hashlib, uuid, datetime

METRICS = ["贴切", "易懂", "新信息", "愿付费", "事件准确", "建议有效"]

def record_prediction(path, case_id, statement, hit_condition, valid_until, rule_version):
    entry = {"prediction_id": uuid.uuid4().hex[:12], "case_id": case_id, "statement": statement,
             "hit_condition": hit_condition, "valid_until": valid_until, "rule_version": rule_version,
             "recorded_at": datetime.datetime.now().isoformat(timespec="seconds"), "result": None}
    payload = json.dumps({k: entry[k] for k in entry if k != "result"}, ensure_ascii=False, sort_keys=True)
    entry["payload_hash"] = hashlib.sha256(payload.encode()).hexdigest()[:16]
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry

def _load(path):
    return [json.loads(l) for l in open(path, encoding="utf-8")] if os.path.exists(path) else []

def record_result(path, prediction_id, hit, metrics):
    if not isinstance(hit, bool):
        raise ValueError("hit 必须为 bool")
    clean = {}
    for m in METRICS:
        v = metrics.get(m)
        if v is not None and not isinstance(v, bool):
            raise ValueError(f"指标 {m} 必须为 bool 或 None")
        clean[m] = v
    rows = _load(path)
    found = False
    for r in rows:
        if r.get("prediction_id") == prediction_id and r["result"] is None:
            r["result"] = {"hit": hit, "metrics": clean}; found = True
    if not found:
        raise KeyError(prediction_id)
    with open(path, "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

def summary(path):
    rows = _load(path)
    done = [r for r in rows if r["result"]]
    out = {"total": len(rows), "resolved": len(done), "hit": sum(1 for r in done if r["result"]["hit"])}
    for m in METRICS:
        vals = [r["result"]["metrics"].get(m) for r in done]
        vals = [v for v in vals if v is not None]
        out[m] = {"true": sum(vals), "denominator": len(vals)}
    return out
