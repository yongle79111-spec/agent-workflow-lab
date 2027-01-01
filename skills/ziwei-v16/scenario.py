#!/usr/bin/env python3
"""V15 个性化情境推演 / 机会风险 / 趋吉避凶升级 / 现实决策辅助（规则见 design.md v15-1）。

输入 V13 判断账本；只组织已有判断与用户选项，不产生新命理判断、不虚构事件。
计分沿用 V13 启发式，未经预测有效性验证，不宣称准确率。
"""
HIGH_RISK = ("医疗", "手术", "投资", "股票", "贷款", "法律", "诉讼", "离婚")
QUJI_ACTIONS = {"事业": "争取：提前参与专业取舍，积累可验证成果",
                "财富": "积累：以可逆小步验证收益模式，不情绪化大额投入",
                "关系": "合作：先对齐预期与边界，再扩大共同投入",
                "迁移": "争取：主动接触新环境机会，先小范围试运行",
                "性格": "积累：把优势用在可观察的场景里复盘",
                "福德": "积累：保留恢复与思考的固定时段"}


def _syn(ledger, topic):
    t = (ledger.get("topics") or {}).get(topic)
    return t.get("synthesis") if isinstance(t, dict) else None


def scenario(ledger, topic, user_facts=None, constraints=None):
    """个性化情境推演：用户事实与推演分开标注。"""
    s = _syn(ledger, topic)
    base = {"topic": topic, "user_facts": list(user_facts or []),
            "constraints": list(constraints or []),
            "source_note": "user_facts 为用户自述，未核实，不作推演证据"}
    if s is None or s.get("direction") == "无法确定":
        return {**base, "degraded": True,
                "conditional": bool(s.get("conditional")) if s else None,
                "uncertainty": s.get("uncertainty") if s else None,
                "conflicts": [c for c in ledger.get("conflicts", [])
                              if c.get("topic") == topic],
                "reason": "主题缺失或无法确定，不补造判断",
                "missing": "需补齐该主题宫位/四化信息后重跑 V13"}
    return {**base, "degraded": False, "direction": s["direction"],
            "strength": s["strength"], "period": s.get("period"),
            "advantage_evidence": s.get("evidence", []),
            "cost_evidence": s.get("counter_evidence", []),
            "conditional": bool(s.get("conditional")),
            "uncertainty": s.get("uncertainty"),
            "conflicts": [c for c in ledger.get("conflicts", [])
                          if c.get("topic") == topic]}


def opportunity_risk(ledger):
    opp, risk, watch = [], [], []
    for topic in (ledger.get("topics") or {}):
        s = _syn(ledger, topic)
        if s is None:
            continue
        item = {"topic": topic, "direction": s["direction"],
                "strength": s["strength"], "period": s.get("period"),
                "evidence": s.get("evidence", []),
                "counter_evidence": s.get("counter_evidence", []),
                "conditional": bool(s.get("conditional")),
                "uncertainty": s.get("uncertainty"),
                "conflicts": [c for c in ledger.get("conflicts", [])
                              if c.get("topic") == topic]}
        if s["direction"] == "支持" and s["strength"] >= 1:
            opp.append(item)
        elif s["direction"] == "不利":
            risk.append(item)
        else:
            watch.append(item)
    opp.sort(key=lambda x: -x["strength"])
    risk.sort(key=lambda x: -x["strength"])
    return {"opportunities": opp, "risks": risk, "watch": watch,
            "note": "混合/弱支持/无法确定单列待观察，不硬分机会风险"}


def quji_bixiong(ledger):
    """趋吉避凶升级：动作属通用经验层，与推演分开标注。"""
    orr = opportunity_risk(ledger)
    quji = [{"topic": o["topic"], "action": QUJI_ACTIONS.get(o["topic"], "积累：小步验证"),
             "condition": (f"时段 {o['period']}，方向支持强度{o['strength']}"
                           + ("；条件判断，具体触发条件账本未提供，不补造" if o["conditional"] else "")
                           + (f"；不确定性：{o['uncertainty']}" if o["uncertainty"] else "")),
             "conflicts": o["conflicts"], "conditional": o["conditional"],
             "uncertainty": o["uncertainty"],
             "observation": "下一次同类场景中，支持依据是否实际出现",
             "layer": "通用经验建议，非命理承诺"} for o in orr["opportunities"]]
    bixiong = [{"topic": r["topic"], "risk_signals": r["counter_evidence"],
                "conflicts": r["conflicts"], "conditional": r["conditional"],
                "uncertainty": r["uncertainty"],
                "prevention": "先确认权限/边界/退出条件，再扩大投入",
                "exit_condition": "风险信号重复出现且无改善时收缩或退出",
                "layer": "通用经验建议，非命理承诺"} for r in orr["risks"]]
    return {"quji": quji, "bixiong": bixiong, "watch": [{"topic": w["topic"], "conflicts": w["conflicts"],
                           "conditional": w["conditional"],
                           "uncertainty": w["uncertainty"]} for w in orr["watch"]]}


def compare_options(ledger, options):
    """现实决策辅助：选项对比，不替用户做决定。全未知/无主题选项不参与排序。"""
    rows = []
    for opt in options:
        name = opt.get("name", "")
        score, support_ev, counter_ev, unknown, conditions = 0, [], [], [], []
        cond_by_topic, unc_by_topic = {}, {}
        for topic in opt.get("topics", []):
            s = _syn(ledger, topic)
            cond_by_topic[topic] = bool(s.get("conditional")) if s else None
            unc_by_topic[topic] = s.get("uncertainty") if s else None
            if s is None or s.get("direction") == "无法确定":
                unknown.append(topic)
                if s is not None:
                    if s.get("conditional"):
                        conditions.append(f"{topic}为条件判断（无法确定），触发条件账本未提供")
                    if s.get("uncertainty"):
                        conditions.append(f"{topic}不确定性：{s['uncertainty']}")
                continue
            if s.get("conditional"):
                conditions.append(f"{topic}为条件判断，具体触发条件账本未提供，不补造")
            if s.get("uncertainty"):
                conditions.append(f"{topic}不确定性：{s['uncertainty']}")
            if s["direction"] == "支持":
                score += s["strength"]; support_ev += s.get("evidence", [])[:3]
            elif s["direction"] == "不利":
                score -= s["strength"]; counter_ev += s.get("counter_evidence", [])[:3]
            else:
                counter_ev += s.get("counter_evidence", [])[:2]
        topics = opt.get("topics", [])
        comparable = bool(topics) and len(unknown) < len(topics)
        haystack = " ".join([name] + list(opt.get("pros", [])) + list(opt.get("cons", []))
                            + list(topics))
        rows.append({"name": name, "score": score if comparable else None,
                     "comparable": comparable,
                     "user_pros": opt.get("pros", []), "user_cons": opt.get("cons", []),
                     "user_source_note": "利弊为用户自述，未核实",
                     "support_evidence": support_ev, "counter_evidence": counter_ev,
                     "unknown_topics": unknown,
                     "conditional": cond_by_topic, "uncertainty": unc_by_topic,
                     "conflicts": [c for c in ledger.get("conflicts", [])
                                   if c.get("topic") in topics],
                     "condition": "；".join(conditions) or "涉及主题判断成立时排序有效；条件变化需重估",
                     "observation": "执行后观察支持/反对依据哪一侧实际出现",
                     "high_risk_note": ("涉及高风险事项，不替代医疗/投资/法律专业判断"
                                        if opt.get("high_risk") is True
                                        or any(k in haystack for k in HIGH_RISK) else None)})
    ranked = sorted([r for r in rows if r["comparable"]], key=lambda r: -r["score"])
    unranked = [r for r in rows if not r["comparable"]]
    return {"options": ranked + unranked,
            "comparable": bool(ranked),
            "reason": None if ranked else "涉及主题全部无法确定，无法比较，不硬排",
            "note": "排序仅供参考，决定权归用户；不可比较选项列于末尾不计分"}
