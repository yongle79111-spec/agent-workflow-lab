"""X3 原型：加权相似度 / 差异分析 / 反事实 / 低区分度断语过滤 / 反馈账本。

设计要点（见 AUDIT.md）：
- 相似度不用裸 Jaccard：类别权重 × 稀有度(IDF) 加权，命宫/身宫主星与四化权重最高，
  空宫等高频特征权重最低，避免"同为常见结构"虚高相似。
- 反事实只做算法敏感性分析：逐项移除支持特征看结论是否翻转，
  人工改盘不是真实命盘，结论不得当作真实对照（数据分级 C/D）。
- 低区分度过滤以样本覆盖率为据：覆盖率越高的断语信息增量越低，降权/标注。
- 反馈账本：事前判断冻结（哈希+时间戳+命中条件），结果后填，禁止事后改判。
"""
import hashlib, json, math
from collections import Counter

CATEGORY_WEIGHT = {  # 类别先验权重（启发式，待真实反馈校准，不宣称最优）
    "ming_star": 3.0,    # 命宫主星
    "shen_star": 2.5,    # 身宫主星
    "transform": 2.0,    # 生年四化
    "palace_star": 1.0,  # 其他宫主星归属
    "combo": 1.5,        # 同宫组合
    "empty": 0.3,        # 空宫（高频，低区分）
    "aux": 0.6,          # 辅星归属
}

def categorize(key):
    if key.startswith("空宫@"): return "empty"
    if "化" in key.split("@")[0]: return "transform"
    if "+" in key: return "combo"
    if key.endswith("@命宫"): return "ming_star"
    if key.endswith("@身宫"): return "shen_star"
    return "palace_star"

def idf_weights(corpus_keys):
    """corpus_keys: list[set[str]] 样本特征集（C级枚举/样本库），返回 {key: idf}。"""
    n = len(corpus_keys) or 1
    df = Counter(k for keys in corpus_keys for k in keys)
    return {k: math.log((n + 1) / (c + 0.5)) + 1.0 for k, c in df.items()}

def idf_from_feature_freq(db_path):
    """全库 IDF：读 X1 全库 feature_freq（518,400 盘 C 级枚举），
    返回 {feature: idf}，公式与 idf_weights 一致。库/duckdb 缺失返回 {}。"""
    try:
        import duckdb
        con = duckdb.connect(str(db_path), read_only=True)
    except Exception:
        return {}
    try:
        total = con.execute("SELECT count(*) FROM charts").fetchone()[0]
        rows = con.execute("SELECT feature, cnt FROM feature_freq").fetchall()
    finally:
        con.close()
    out = {f: math.log((total + 1) / (c + 0.5)) + 1.0 for f, c in rows}
    # 业务四化键为「星化X」（无宫位）：按各宫计数汇总对齐，避免回退默认权重
    agg = {}
    for f, c in rows:
        head = f.split("@")[0]
        if "化" in head:
            agg[head] = agg.get(head, 0) + c
    for f, c in agg.items():
        out[f] = math.log((total + 1) / (c + 0.5)) + 1.0
    return out

def weighted_similarity(keys_a, keys_b, idf=None):
    """加权 Jaccard：sum(w∩)/sum(w∪)，w=类别权重×IDF（无语料时 IDF=1）。"""
    idf = idf or {}
    def w(k): return CATEGORY_WEIGHT[categorize(k)] * idf.get(k, 1.0)
    inter = sum(w(k) for k in keys_a & keys_b)
    union = sum(w(k) for k in keys_a | keys_b)
    return round(inter / union, 4) if union else 1.0

def diff_analysis(keys_a, keys_b, idf=None, top=10):
    """差异排序：只在 A / 只在 B 的特征按权重降序——最能解释两盘结论差异者靠前。"""
    idf = idf or {}
    def w(k): return round(CATEGORY_WEIGHT[categorize(k)] * idf.get(k, 1.0), 3)
    only_a = sorted(keys_a - keys_b, key=w, reverse=True)
    only_b = sorted(keys_b - keys_a, key=w, reverse=True)
    return {"similarity": weighted_similarity(keys_a, keys_b, idf),
            "shared": sorted(keys_a & keys_b),
            "only_a": [(k, w(k)) for k in only_a[:top]],
            "only_b": [(k, w(k)) for k in only_b[:top]]}

def counterfactual(keys, conclude, support=None):
    """反事实敏感性：逐项移除特征重跑 conclude(keys)->set[结论]。
    返回每条结论的必要支持（移除即翻转）与冗余支持；support 缺省=全部特征。
    注意：人工移除特征仅为算法敏感性分析，非真实命盘对照。"""
    base = conclude(set(keys))
    candidates = list(support) if support is not None else sorted(keys)
    necessary, redundant = {}, []
    for k in candidates:
        after = conclude(set(keys) - {k})
        lost = base - after
        if lost:
            for c in lost: necessary.setdefault(c, []).append(k)
        else:
            redundant.append(k)
    return {"base_conclusions": sorted(base),
            "necessary_support": {c: sorted(v) for c, v in necessary.items()},
            "redundant_features": redundant,
            "note": "人工单变量移除=算法敏感性分析(C/D级)，非真实命盘对照"}

def coverage_filter(conclusions_with_coverage, threshold_pct=50.0):
    """低区分度过滤：覆盖率≥阈值的断语降权标注，不删除（保留可追溯）。
    输入 [(结论, 覆盖率%)]，输出带等级：keep / downgrade(通用断语)。"""
    out = []
    for text, pct in conclusions_with_coverage:
        level = "downgrade" if pct >= threshold_pct else "keep"
        out.append({"conclusion": text, "coverage_pct": pct, "level": level,
                    "reason": f"样本覆盖率{pct}%≥{threshold_pct}%，区分度低" if level == "downgrade" else "区分度可接受"})
    return out

class FeedbackLedger:
    """事前判断冻结账本：append-only，冻结后改判须新记录并引用原记录。
    指标分离：贴切/易懂/新信息/付费意愿/事件准确/建议有效 分开记，不合并。"""
    METRICS = ["fit", "clarity", "new_info", "willing_pay", "event_accurate", "advice_useful"]
    def __init__(self): self.records = []
    def freeze(self, case_id, question, prediction, hit_condition, valid_until, rule_version):
        rec = {"case_id": case_id, "question": question, "prediction": prediction,
               "hit_condition": hit_condition, "valid_until": valid_until,
               "rule_version": rule_version, "outcome": None, "metrics": {}}
        rec["hash"] = hashlib.sha256(json.dumps(rec, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]
        self.records.append(rec); return rec["hash"]
    def settle(self, hash_, outcome, metrics):
        for r in self.records:
            if r["hash"] == hash_:
                assert r["outcome"] is None, "已结算记录不可改判，须新记录引用原hash"
                r["outcome"] = outcome
                r["metrics"] = {k: metrics.get(k) for k in self.METRICS}
                return r
        raise KeyError(hash_)
    def stats(self):
        settled = [r for r in self.records if r["outcome"] is not None]
        return {"total": len(self.records), "settled": len(settled),
                "by_metric": {m: [r["metrics"][m] for r in settled if r["metrics"].get(m) is not None]
                              for m in self.METRICS}}
