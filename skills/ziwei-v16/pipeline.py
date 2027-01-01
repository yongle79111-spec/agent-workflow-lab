#!/usr/bin/env python3
"""V16 整合流水线统一入口。

链路: V12 parser 解析 -> V12 rules 结构事实 -> V13 engine 三路线/冲突/反证
-> V15 scenario 情境/机会风险/趋吉避凶/决策对比 -> 输出后台账本 JSON。
V14 反馈闭环为可选接口(--feedback, consent 严格 True 才落盘)。
表达层不在代码内: 账本交宿主模型按 expression-lite.md 组织前台语言。
权重/计分均为启发式, 未经预测有效性验证, 不宣称准确率。
用法:
  python3 pipeline.py <命盘文本> [--age N] [--year YYYY] [--topic 事业]
      [--facts "事实1;事实2"] [--options "选项A;选项B"]
      [--feedback 符合 --consent --store data/cases.jsonl]
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import parser as v12parser  # noqa: E402
import rules as v12rules  # noqa: E402
import engine as v13engine  # noqa: E402
import scenario as v15scenario  # noqa: E402
import case_memory as v14memory  # noqa: E402


def run(chart_text, age=None, year=None, topic=None, user_facts=None,
        options=None):
    chart = v12parser.parse(chart_text)
    facts = v12rules.compute(chart, age=age, year=year)
    ledger = v13engine.analyze(chart, age=age, year=year)
    out = {
        "schema_version": "v16-1",
        "chart_completeness": chart.get("completeness"),
        "degraded": ledger.get("degraded"),
        "topics": {t: v["synthesis"] for t, v in ledger["topics"].items()},
        "conflicts": ledger["conflicts"],
        "opportunity_risk": v15scenario.opportunity_risk(ledger),
        "quji_bixiong": v15scenario.quji_bixiong(ledger),
        "note": "后台判断账本; 前台表达按 expression-lite.md; "
                "权重启发式未经预测有效性验证",
    }
    if topic:
        out["scenario"] = v15scenario.scenario(ledger, topic, user_facts)
    if options:
        out["decision"] = v15scenario.compare_options(
            ledger, [{"name": o} for o in options])
    out["_facts_keys"] = sorted(facts.keys())
    return out, ledger


def main(argv=None):
    ap = argparse.ArgumentParser(description="V16 紫微整合流水线")
    ap.add_argument("chart_file", help="文墨天机导出文本文件")
    ap.add_argument("--age", type=int)
    ap.add_argument("--year", type=int)
    ap.add_argument("--topic")
    ap.add_argument("--facts", help="用户自述事实, 分号分隔")
    ap.add_argument("--options", help="决策选项, 分号分隔")
    ap.add_argument("--feedback", help="V14 反馈枚举值")
    ap.add_argument("--consent", action="store_true",
                    help="授权落盘(严格 consent)")
    ap.add_argument("--store", default="data/cases.jsonl")
    a = ap.parse_args(argv)
    text = Path(a.chart_file).read_text(encoding="utf-8")
    out, ledger = run(text, a.age, a.year, a.topic,
                      a.facts.split(";") if a.facts else None,
                      a.options.split(";") if a.options else None)
    if a.feedback:
        topic = a.topic or "事业"
        syn = ledger["topics"].get(topic, {}).get("synthesis", {})
        rec = {"topic": topic, "feedback": a.feedback,
               "direction": syn.get("direction", "无法确定"),
               "strength": syn.get("strength")}
        out["feedback_store"] = v14memory.store_record(
            rec, a.store, consent=a.consent)
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
