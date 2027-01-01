#!/usr/bin/env python3
"""100X 整合验收入口：Alpha(X5) + X4 时间分层融合 + X6 账本自动入账接口。

接口对齐（INTERFACE.md）：
- X1 rarity_map / X2 evaluate / X3 counterfactual+coverage_filter 由 Alpha 内部整合
- X4 analyze(chart, age, year) -> topics[topic].fusion.layers{本命/大限/流年}
- X6 record_prediction(consent 严格 True 才落盘)；自动入账默认关闭，
  须显式 consent=True + hit_condition + valid_until，缺一拒绝不静默。
V16 冻结不动；权重启发式未经预测有效性验证。
用法: 100x-venv/bin/python alpha2.py <命盘> --age 45 --year 2027 --topic 事业 [--json]
"""
import argparse, importlib.util, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "x5"))
sys.path.insert(0, str(ROOT.parent / "v16" / "ziwei-v16"))


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


alpha = _load("x5_alpha", ROOT / "x5" / "alpha.py")
x4 = _load("x4_engine", ROOT / "x4" / "engine.py")
x6ledger = _load("x6_ledger", ROOT / "x6" / "ledger.py")
v16parser = _load("v16_parser", ROOT.parent / "v16" / "ziwei-v16" / "parser.py")

RULE_VERSION = "100x-integration-1"


def run(chart_text, age=None, year=None, topic="事业", question=None,
        ledger_path=None, consent=False, case_id=None, level="C",
        hit_condition=None, valid_until=None):
    rep = alpha.run(chart_text, age=age, topic=topic, question=question)
    chart = v16parser.parse(chart_text)
    x4out = x4.analyze(chart, age=age, year=year)
    fusion = (x4out["topics"].get(topic) or {}).get("fusion", {})
    layers = fusion.get("layers", {})
    missing_layers = [k for k in ("本命", "大限", "流年") if k not in layers]
    x4_degrade = (f"X4主题{topic}缺失或分层不全:{missing_layers}，接口错配降级"
                  if missing_layers else None)
    rep["schema_version"] = "100x-integration-1"
    rep["time_layers"] = {
        "topic": topic, "age": age, "year": year,
        "layers": {k: {"direction": v["direction"], "support": v["support"],
                       "counter": v["counter"], "conflict": v["conflict"],
                       "degraded": v["degraded"]}
                   for k, v in layers.items()},
        "cross_layer": fusion.get("cross_layer", []),
        "degraded": x4_degrade or x4out.get("degraded"),
        "judgment_source": "main_judgment来自Alpha/V16，X4分层为并列展示未参与主判断与入账",
        "note": x4out.get("note"),
    }
    rep["ledger"] = {"recorded": False, "reason": "自动入账默认关闭"}
    if ledger_path:
        main = rep.get("main_judgment")
        if consent is not True:
            rep["ledger"]["reason"] = "consent 非严格 True，拒绝落盘"
        elif not main:
            rep["ledger"]["reason"] = "主判断无法确定，不入账不补造"
        elif not hit_condition or not valid_until or not case_id:
            rep["ledger"]["reason"] = "缺 hit_condition/valid_until/case_id，拒绝入队"
        else:
            entry = x6ledger.record_prediction(
                ledger_path, True, case_id, level,
                topic if topic in {"事业", "婚姻", "性格", "家庭", "人际", "财富", "健康"} else "其他",
                f"{topic}方向{main['direction']}强度{main['strength']}"[:200],
                hit_condition, valid_until, RULE_VERSION,
                features=sorted(rep.get("feature_rarity", {}))[:20])
            rep["ledger"] = {"recorded": True,
                             "prediction_id": entry["prediction_id"],
                             "level": level}
    return rep


def main(argv=None):
    ap = argparse.ArgumentParser(description="100X Integration Alpha")
    ap.add_argument("chart_file")
    ap.add_argument("--age", type=int)
    ap.add_argument("--year", type=int)
    ap.add_argument("--topic", default="事业")
    ap.add_argument("--question")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    text = Path(args.chart_file).read_text(encoding="utf-8")
    rep = run(text, age=args.age, year=args.year, topic=args.topic,
              question=args.question)
    if args.json:
        print(json.dumps(rep, ensure_ascii=False, indent=1))
    else:
        print(alpha.render_markdown(rep))
        tl = rep["time_layers"]
        print("\n时间分层（X4 融合）：")
        if tl.get("degraded"):
            print(f"- 降级：{tl['degraded']}")
        for layer, v in tl["layers"].items():
            print(f"- {layer}：{v['direction']}（支持{v['support']}/反证{v['counter']}）"
                  + (f" 降级:{v['degraded']}" if v["degraded"] else ""))
        for c in tl["cross_layer"]:
            print(f"- 跨层：{c['layers']} {c['note']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
