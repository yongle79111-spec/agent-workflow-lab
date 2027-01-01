#!/usr/bin/env python3
"""100X Alpha（X5 趋吉避凶与产品表达）：个人可用增强版统一入口。

整合：V16 pipeline 判断账本 + X1 特征稀有度（全库 518,400 盘 C 级枚举）
+ X2 格局引擎 + X3 反事实/低区分度降权。表达遵循 V16 expression-lite
第六节：一篇短答一个主判断，依据贴判断，条件进「如果」，行动接情境，
验证落到下一次可见变化。代码只产结构化报告与骨架文本，宿主模型按
SKILL.md 润色前台语言；不产生新命理判断，权重启发式未经预测有效性验证。
用法: 100x-venv/bin/python alpha.py <命盘文本> [--age N] [--topic 事业]
"""
import argparse, json, os, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "x2"))
sys.path.insert(0, str(ROOT / "x3"))
sys.path.insert(0, str(ROOT.parent / "v16" / "ziwei-v16"))
import features as feat_mod          # noqa: E402
import importlib.util as _ilu        # noqa: E402
_spec = _ilu.spec_from_file_location("x2_engine", ROOT / "x2" / "engine.py")
geju_engine = _ilu.module_from_spec(_spec); _spec.loader.exec_module(geju_engine)
import prototype as x3               # noqa: E402
import pipeline as v16               # noqa: E402
import parser as v16parser           # noqa: E402

DB = ROOT / "x1" / "full" / "renhuai_full.duckdb"


def rarity_map(keys, star_palace=None):
    """X1 稀有度：全库 518,400 盘口径；库缺失时降级标注不补造。

    四化特征键为「星化X」，全库 feature_freq 为「星化X@宫」，
    须经 star_palace 翻译后查询；查无此特征标 unknown（pct=None），
    不得报 0% 假稀有。"""
    if not DB.exists():
        return {}, "稀有度库缺失，降级：无覆盖率数据"
    try:
        import duckdb
    except ImportError:
        return {}, "duckdb 未安装（用 100x-venv 运行），稀有度降级"
    con = duckdb.connect(str(DB), read_only=True)
    total = con.execute("SELECT count(*) FROM charts").fetchone()[0]
    out = {}
    for k in keys:
        qk = k
        if "化" in k and "@" not in k and star_palace:
            star = k.split("化")[0]
            if star in star_palace:
                qk = f"{k}@{star_palace[star]}"
        row = con.execute(
            "SELECT cnt FROM feature_freq WHERE feature=?", [qk]).fetchone()
        if row is None:
            out[k] = {"count": None, "total": total, "pct": None,
                      "known": False, "matched_feature": qk}
        else:
            out[k] = {"count": row[0], "total": total, "known": True,
                      "matched_feature": qk,
                      "pct": round(100 * row[0] / total, 3) if total else None}
    con.close()
    return out, (f"稀有度口径：Renhuai123 全库 {total} 盘（C级枚举，60甲子汇总；"
                 "引擎口径与文墨/V16差异未逐项对拍）")


def _conclude_factory(hits, star_palace):
    """反事实结论集：格局所依赖的 星@实际宫 特征齐备才保留（含破格格局）。"""
    deps = {}
    for h in hits:
        if h.get("error"):
            continue
        deps[h["pattern"]] = {f"{s}@{star_palace[s]}" for s in h.get("stars", [])
                              if s in star_palace}
    def conclude(keys):
        return {p for p, d in deps.items() if d and d <= keys}
    return conclude, deps


def run(chart_text, age=None, topic="事业", question=None):
    out, ledger = v16.run(chart_text, age=age, topic=topic)
    chart = v16parser.parse(chart_text)
    feat = feat_mod.chart_features(chart)
    keys = feat_mod.feature_keys(feat)
    rarity, rarity_note = rarity_map(sorted(keys), feat["star_palace"])
    hits = geju_engine.evaluate(feat)
    conclude, deps = _conclude_factory(hits, feat["star_palace"])
    support = sorted(set().union(*deps.values())) if deps else []
    cf = x3.counterfactual(keys, conclude, support=support) if deps else None

    # 低区分度降权：结论支撑特征覆盖率≥50% 视为通用断语
    conclusions = []
    for h in hits:
        if h.get("error"):
            continue
        dep_pcts = [rarity[d]["pct"] for d in deps.get(h["pattern"], [])
                    if d in rarity and rarity[d]["pct"] is not None]
        cov = max(dep_pcts) if dep_pcts else None
        if cov is None:
            continue  # 稀有度未知：跳过区分度评级，不当0%覆盖
        partial = len(dep_pcts) < len(deps.get(h["pattern"], []))
        conclusions.append((f"格局「{h['pattern']}」{'破格' if h.get('broken') else '成立'}"
                            + ("（部分依赖稀有度未知，覆盖为部分数据）" if partial else ""), cov))
    graded = x3.coverage_filter(conclusions) if conclusions else []

    qb = out["quji_bixiong"]
    main = None
    syn = (out["topics"] or {}).get(topic)
    if syn and syn.get("direction") != "无法确定":
        main = {"topic": topic, "direction": syn["direction"],
                "strength": syn["strength"], "period": syn.get("period"),
                "evidence": syn.get("evidence", []),
                "counter_evidence": syn.get("counter_evidence", []),
                "conditional": bool(syn.get("conditional")),
                "uncertainty": syn.get("uncertainty")}
    # 判断转机会/风险/条件/行动/验证/退出（通用经验层，与推演分开标注）
    actions = []
    for q in qb["quji"]:
        actions.append({"kind": "机会", "topic": q["topic"],
                        "action": q["action"], "condition": q["condition"],
                        "verify": q["observation"],
                        "exit": "验证信号连续两次未出现则收缩投入并重估",
                        "layer": q["layer"]})
    for b in qb["bixiong"]:
        actions.append({"kind": "风险", "topic": b["topic"],
                        "action": b["prevention"],
                        "condition": "风险信号：" + "；".join(map(str, b["risk_signals"])),
                        "verify": "下一次同类场景中风险信号是否重复出现",
                        "exit": b["exit_condition"], "layer": b["layer"]})
    return {
        "schema_version": "100x-alpha-1",
        "question": question, "topic": topic,
        "main_judgment": main,
        "degraded": main is None,
        "degrade_reason": None if main else "主题无法确定或缺失，不补造判断",
        "geju_hits": hits, "conclusion_grades": graded,
        "feature_rarity": rarity, "rarity_note": rarity_note,
        "counterfactual": cf, "counterfactual_note": "星位依赖删除敏感性，非格局复算", "actions": actions,
        "conflicts": out["conflicts"],
        "note": "权重启发式未经预测有效性验证；稀有度为C级枚举全库口径；"
                "行动建议为通用经验层，非命理承诺",
    }


def render_markdown(rep):
    lines = []
    m = rep["main_judgment"]
    if m:
        cond = "（条件判断，条件未完整提供）" if m.get("conditional") else ""
        unc = f"，不确定性：{m['uncertainty']}" if m.get("uncertainty") else ""
        lines.append(f"主判断（{m['topic']}）：方向{m['direction']}{cond}"
                     f"（强度{m['strength']}，时段{m['period'] or '未标注'}{unc}）。")
        if m["evidence"]:
            lines.append("依据就在判断旁边：" + "；".join(map(str, m["evidence"][:3])) + "。")
        if m["counter_evidence"]:
            lines.append("反向信号：" + "；".join(map(str, m["counter_evidence"][:3])) + "。")
    else:
        lines.append(f"这个主题现在判断不了：{rep['degrade_reason']}。")
    keep = [g for g in rep["conclusion_grades"] if g["level"] == "keep"]
    down = [g for g in rep["conclusion_grades"] if g["level"] == "downgrade"]
    if keep:
        lines.append("按代理指标保留的结构：" + "、".join(
            f"{g['conclusion']}（支撑单特征最大覆盖{g['coverage_pct']}%，降权代理指标）" for g in keep) + "。")
    if down:
        lines.append("按代理指标降权的结构，只作背景不作主判断："
                     + "、".join(g["conclusion"] for g in down) + "。")
    cf = rep.get("counterfactual") or {}
    if cf.get("necessary_support"):
        lines.append("星位依赖删除检查中的必要支撑（星位依赖删除敏感性，非格局复算）：" + "；".join(
            f"{k}依赖{','.join(v)}" for k, v in cf["necessary_support"].items()) + "。")
    acts = [a for a in rep["actions"] if a["topic"] == rep["topic"]] or rep["actions"]
    for a in acts[:4]:
        lines.append(f"如果条件成立（{a['condition']}），{a['kind']}面可以这样做："
                     f"{a['action']}。值得观察的是：{a['verify']}；{a['exit']}。")
    lines.append(f"（{rep['rarity_note']}；{rep['note']}）")
    return "\n\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description="100X Alpha")
    ap.add_argument("chart_file")
    ap.add_argument("--age", type=int)
    ap.add_argument("--topic", default="事业")
    ap.add_argument("--question")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    text = Path(args.chart_file).read_text(encoding="utf-8")
    rep = run(text, age=args.age, topic=args.topic, question=args.question)
    print(json.dumps(rep, ensure_ascii=False, indent=1) if args.json
          else render_markdown(rep))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
