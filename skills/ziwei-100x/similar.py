"""X3 相似命盘 + 四化消融敏感性分析 + 通用断语覆盖率（样本分布内频率）。"""
from features import feature_keys
from geju import evaluate

def similarity(feat_a, feat_b, weights=None):
    """加权 Jaccard；weights={feature:权重} 缺省等权。缺失宫位输入返回 None 不参与统计。"""
    if feat_a.get("missing_palaces") or feat_b.get("missing_palaces"):
        return None
    a, b = feature_keys(feat_a), feature_keys(feat_b)
    if not a or not b:
        return None
    w = weights or {}
    num = sum(w.get(k, 1.0) for k in a & b)
    den = sum(w.get(k, 1.0) for k in a | b)
    return round(num / den, 4) if den else None

def nearest(feat, rows, k=5):
    scored = []
    for r in rows:
        f = {"star_palace": r["star_palace"], "transforms": r["transforms"],
             "palace_stars": {}}
        # palace_stars 由 star_palace 重建
        from features import PALACES, MAIN_STARS
        f["palace_stars"] = {p: [s for s in MAIN_STARS if r["star_palace"].get(s) == p] for p in PALACES}
        scored.append((similarity(feat, f), r["id"]))
    return sorted(scored, reverse=True)[:k]

def counterfactual(feat):
    """逐项去掉四化/主星归属，观察格局结论变化。"""
    base = {h["pattern"] for h in evaluate(feat) if h.get("hit")}
    changes = []
    for star in list(feat["transforms"]):
        f2 = {**feat, "transforms": {k: v for k, v in feat["transforms"].items() if k != star}}
        after = {h["pattern"] for h in evaluate(f2) if h.get("hit")}
        if after != base:
            changes.append({"remove": f"{star}化{feat['transforms'][star]}",
                            "lost": sorted(base - after), "gained": sorted(after - base)})
    return {"base_patterns": sorted(base), "changes": changes}

def statement_coverage(rows, pattern_name):
    """某格局结论在样本中的覆盖率——越高越通用、区分度越低。"""
    from features import PALACES, MAIN_STARS
    hit = 0
    for r in rows:
        f = {"star_palace": r["star_palace"], "transforms": r["transforms"],
             "palace_stars": {p: [s for s in MAIN_STARS if r["star_palace"].get(s) == p] for p in PALACES}}
        if any(h["pattern"] == pattern_name and h.get("hit") for h in evaluate(f)):
            hit += 1
    return {"pattern": pattern_name, "hit": hit, "total": len(rows),
            "pct": round(100 * hit / len(rows), 2) if rows else 0}
