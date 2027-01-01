#!/usr/bin/env python3
"""V13 多流派独立推演 / 综合判断 / 冲突识别 / 反证机制（规则见 design.md v13-1）。

输入 V12 parser.py 的结构化命盘 JSON；输出后台判断账本 JSON。
权重为传统通例启发式，未经预测有效性验证，不宣称准确率。
用法: python3 engine.py <chart.json> [--age N] [--year YYYY]
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rules as v12rules  # noqa: E402

TOPICS = {"性格": "命宫", "事业": "官禄宫", "财富": "财帛宫",
          "关系": "夫妻宫", "迁移": "迁移宫", "福德": "福德宫"}
BRIGHTNESS = {"庙": 1.0, "旺": 0.7, "得": 0.3, "利": 0.1, "平": 0.0, "不": -0.3, "陷": -0.7}
AUSPICIOUS = {"左辅", "右弼", "文昌", "文曲", "天魁", "天钺"}
MALEFIC = {"擎羊", "陀罗", "火星", "铃星"}
VOID = {"地空", "地劫"}
ROUTE_WEIGHTS = {"feixing": 1.2, "sanhe": 1.0, "geju": 0.8}
BIRTH_T = {"禄": 2.0, "权": 1.5, "科": 1.0, "忌": -2.5}
SELF_T = {"禄": -0.8, "权": -0.4, "科": -0.3, "忌": 0.5}  # 离心；向心反号×0.7


def _strength(score):
    a = abs(score)
    return 0 if a < 1 else 1 if a < 2.5 else 2 if a < 4.5 else 3


def _judgment(route, topic, palace, support, counter, evidence, counter_ev,
              period="本命", degraded=None, undetermined=False):
    score = round(support - counter, 2)
    if undetermined:
        direction, strength = "无法确定", 0
    elif score >= 0.8:
        direction, strength = "支持", _strength(score)
    elif score <= -0.8:
        direction, strength = "不利", _strength(score)
    else:
        direction, strength = "混合", 0
    conditional = False
    dominant, opposing = max(support, counter), min(support, counter)
    if direction in ("支持", "不利") and dominant > 0 and opposing / dominant >= 0.6:
        # 反证（与主导方向相反一侧）占比≥60%：降档+条件标注
        strength = max(0, strength - 1)
        conditional = True
    if direction == "不利":
        evidence, counter_ev = counter_ev, evidence
    return {"route": route, "topic": topic, "palace": palace, "direction": direction,
            "strength": strength, "score": score, "support": round(support, 2),
            "counter": round(counter, 2), "evidence": evidence,
            "counter_evidence": counter_ev, "period": period,
            "conditional": conditional, "degraded": degraded}


def _weighted_palaces(chart, facts, palace_name):
    """[(宫dict, 权重, 关系)] 本宫1.0 三合0.6 对宫0.5；缺失返回 None。"""
    by_name = {p["name"]: p for p in chart["palaces"]}
    rel = facts["sanfang_sizheng"].get(palace_name)
    if not by_name[palace_name].get("present") or rel is None:
        return None
    # 部分宫位缺失安全降级: 三合/对宫缺失只跳过该宫, 不崩溃不补造
    out = [(by_name[palace_name], 1.0, "本宫")]
    missing = []
    for n in rel["trines"]:
        if n and by_name.get(n, {}).get("present"):
            out.append((by_name[n], 0.6, "三合"))
        else:
            missing.append(n or "三合宫")
    opp = rel["opposite"]
    if opp and by_name.get(opp, {}).get("present"):
        out.append((by_name[opp], 0.5, "对宫"))
    else:
        missing.append(opp or "对宫")
    if missing:
        out.append(({"name": "缺失:" + "、".join(missing), "major_stars": [],
                     "minor_stars": [], "_missing": missing}, 0.0, "缺失"))
    return out


def _missing_note(wp):
    for p, w, _ in wp:
        if p.get("_missing"):
            return "三方四正部分宫位缺失（" + "、".join(p["_missing"]) + "），相关结论降级"
    return None


def route_sanhe(chart, facts, topic, palace_name, period):
    wp = _weighted_palaces(chart, facts, palace_name)
    if wp is None:
        return _judgment("sanhe", topic, palace_name, 0, 0, [], [], period,
                         degraded="主题宫缺失或地支缺失", undetermined=True)
    support = counter = 0.0
    ev, cev = [], []
    degraded = _missing_note(wp)
    for palace, w, rel in wp:
        for star in palace.get("major_stars", []):
            b = BRIGHTNESS.get(star.get("brightness"))
            if b is None:
                continue
            v = b * w
            item = f"{rel}{palace['name']}{star['name']}({star['brightness']}) {v:+.2f}"
            if v >= 0:
                support += v; ev.append(item)
            else:
                counter += -v; cev.append(item)
        for star in palace.get("minor_stars", []):
            name = star["name"]
            v = (0.5 if name in AUSPICIOUS else 0.8 if name == "禄存" else
                 0.3 if name == "天马" else -0.6 if name in MALEFIC else
                 -0.5 if name in VOID else 0.0) * w
            if v == 0:
                continue
            item = f"{rel}{palace['name']}{name} {v:+.2f}"
            if v > 0:
                support += v; ev.append(item)
            else:
                counter += -v; cev.append(item)
    return _judgment("sanhe", topic, palace_name, support, counter, ev, cev, period, degraded)


def route_feixing(chart, facts, topic, palace_name, period):
    wp = _weighted_palaces(chart, facts, palace_name)
    if wp is None:
        return _judgment("feixing", topic, palace_name, 0, 0, [], [], period,
                         degraded="主题宫缺失或地支缺失", undetermined=True)
    weights = {p["name"]: w for p, w, _ in wp if w > 0}
    support = counter = 0.0
    ev, cev = [], []
    degraded = _missing_note(wp)
    landings = facts["birth_transform_landings"]
    if any(v is None for v in landings.values()):
        degraded = (degraded + "；" if degraded else "") + "生年四化部分缺失，飞星强度封顶1"
    for key, landing in landings.items():
        if not landing or landing["palace"] not in weights:
            continue
        v = BIRTH_T[landing["transform"]] * weights[landing["palace"]]
        item = f"生年{landing['star']}化{landing['transform']}入{landing['palace']} {v:+.2f}"
        if v > 0:
            support += v; ev.append(item)
        else:
            counter += -v; cev.append(item)
    for st in facts["self_transforms"]["computed"]:
        if st["palace"] != palace_name:
            continue
        v = SELF_T[st["transform"]]
        if st["direction"] == "向心":
            v = -v * 0.7
        item = f"{palace_name}{st['star']}{st['direction']}自化{st['transform']} {v:+.2f}"
        if v > 0:
            support += v; ev.append(item)
        else:
            counter += -v; cev.append(item)
    j = _judgment("feixing", topic, palace_name, support, counter, ev, cev, period, degraded)
    if degraded:
        j["strength"] = min(j["strength"], 1)
    return j


def _stars_in(chart, palace_names):
    by_name = {p["name"]: p for p in chart["palaces"]}
    out = {}
    for n in palace_names:
        if n not in by_name:
            continue
        for kind in ("major_stars", "minor_stars"):
            for s in by_name[n].get(kind, []):
                out.setdefault(s["name"], (n, s.get("brightness")))
    return out


def route_geju(chart, facts, topic, palace_name, period):
    wp = _weighted_palaces(chart, facts, palace_name)
    if wp is None:
        return _judgment("geju", topic, palace_name, 0, 0, [], [], period,
                         degraded="主题宫缺失或地支缺失", undetermined=True)
    names = [p["name"] for p, w, _ in wp if w > 0]
    stars = _stars_in(chart, names)
    by_name = {p["name"]: p for p in chart["palaces"]}
    own = {s["name"] for s in by_name[palace_name].get("major_stars", [])}
    support = counter = 0.0
    ev, cev = [], []

    def add(v, label):
        nonlocal support, counter
        item = f"{label} {v:+.2f}"
        if v > 0:
            support += v; ev.append(item)
        else:
            counter += -v; cev.append(item)

    if {"紫微", "天府"} <= own:
        add(2.0, f"紫府同宫于{palace_name}")
    if "天府" in stars and "天相" in stars:
        add(1.5, "府相朝垣（三方会照）")
    if {"天机", "太阴", "天同", "天梁"} <= set(stars):
        add(1.5, "机月同梁（三方会照）")
    if {"七杀", "破军", "贪狼"} <= set(stars):
        raw = [stars[s][1] for s in ("七杀", "破军", "贪狼")]
        if all(b in BRIGHTNESS for b in raw):
            total = sum(BRIGHTNESS[b] for b in raw)
            if total > 0:
                add(1.0, "杀破狼会照（庙旺）")
            elif total < 0:
                add(-1.0, "杀破狼会照（落陷）")
    if "禄存" in stars and "天马" in stars:
        add(1.5, "禄马交驰（三方会照）")
    if "贪狼" in own and ({"火星", "铃星"} & {s["name"] for s in by_name[palace_name].get("minor_stars", [])}):
        add(1.5, f"火铃贪同宫于{palace_name}")
    if all(s in stars and stars[s][1] in ("庙", "旺") for s in ("太阳", "太阴")):
        add(1.5, "日月并明（三方会照）")
    if palace_name == "命宫":
        branches = {p["branch"]: p for p in chart["palaces"] if p.get("branch")}
        ming = by_name["命宫"].get("branch")
        if ming:
            i = v12rules.BRANCHES.index(ming)
            neigh = [branches.get(v12rules.BRANCHES[(i + d) % 12]) for d in (-1, 1)]
            neigh_stars = [{s["name"] for s in p.get("minor_stars", [])} if p else set()
                           for p in neigh]
            def clipped(a, b):
                return (a in neigh_stars[0] and b in neigh_stars[1]) or \
                       (b in neigh_stars[0] and a in neigh_stars[1])
            if clipped("地空", "地劫"):
                add(-1.5, "空劫夹命")
            if clipped("擎羊", "陀罗") and any(
                    s.get("transform") == "忌" for s in by_name["命宫"].get("major_stars", [])):
                add(-2.0, "羊陀夹忌")
            neigh_ji = [bool(p) and any(s.get("transform") == "忌"
                                        for s in p.get("major_stars", [])) for p in neigh]
            if "天相" in own and (("擎羊" in neigh_stars[0] and neigh_ji[1]) or
                                  ("擎羊" in neigh_stars[1] and neigh_ji[0])):
                add(-1.5, "刑忌夹印")
    if not ev and not cev:
        return _judgment("geju", topic, palace_name, 0, 0, [], [], period,
                         degraded=_missing_note(wp) or "无预定义格局命中，不凑数",
                         undetermined=True)
    return _judgment("geju", topic, palace_name, support, counter, ev, cev, period,
                     _missing_note(wp))


ROUTES = {"sanhe": route_sanhe, "feixing": route_feixing, "geju": route_geju}


def synthesize(topic, palace_name, judgments):
    usable = [j for j in judgments if j["direction"] != "无法确定"]
    conflicts = []
    for i, a in enumerate(judgments):
        for b in judgments[i + 1:]:
            if {a["direction"], b["direction"]} == {"支持", "不利"} \
                    and a["strength"] >= 1 and b["strength"] >= 1:
                conflicts.append({"topic": topic, "type": "方向冲突",
                                  "routes": [a["route"], b["route"]],
                                  "detail": f"{a['route']}={a['direction']}(强度{a['strength']}) vs "
                                            f"{b['route']}={b['direction']}(强度{b['strength']})",
                                  "resolution": "按路线权重裁决，败方依据保留为反证"})
            elif a["direction"] == b["direction"] and a["direction"] in ("支持", "不利") \
                    and abs(a["strength"] - b["strength"]) >= 2:
                conflicts.append({"topic": topic, "type": "强度悬殊",
                                  "routes": [a["route"], b["route"]],
                                  "detail": f"强度{a['strength']} vs {b['strength']}",
                                  "resolution": "方向一致合并，强度取综合分档"})
            if a["period"] != b["period"] and {a["direction"], b["direction"]} == {"支持", "不利"}:
                conflicts.append({"topic": topic, "type": "时段矛盾",
                                  "routes": [a["route"], b["route"]],
                                  "detail": f"{a['period']} vs {b['period']} 方向相反",
                                  "resolution": "分时段分列，不合并"})
    periods = {j["period"] for j in usable}
    if len(periods) > 1:
        by_period, sub_conflicts = {}, []
        for per in sorted(periods):
            sub, sc = synthesize(topic, palace_name,
                                 [j for j in judgments if j["period"] == per])
            by_period[per] = sub
            sub_conflicts += sc
        return {"topic": topic, "palace": palace_name, "direction": "混合",
                "strength": 0, "score": 0.0, "evidence": [], "counter_evidence": [],
                "conditional": True, "by_period": by_period,
                "uncertainty": "跨时段判断分列于 by_period，不合并"}, conflicts + sub_conflicts
    if not usable:
        return {"topic": topic, "palace": palace_name, "direction": "无法确定",
                "strength": 0, "score": 0.0, "evidence": [], "counter_evidence": [],
                "conditional": False, "uncertainty": "三路线均无法确定"}, conflicts
    wsum = sum(ROUTE_WEIGHTS[j["route"]] for j in usable)
    score = round(sum(ROUTE_WEIGHTS[j["route"]] * j["score"] for j in usable) / wsum, 2)
    direction = "支持" if score >= 0.8 else "不利" if score <= -0.8 else "混合"
    strength = _strength(score) if direction != "混合" else 0
    ev, cev, uncertainty = [], [], []
    for j in usable:
        # 还原正/负两侧后按综合方向统一归属
        if j["direction"] == "不利":
            pos, neg = j["counter_evidence"], j["evidence"]
        else:
            pos, neg = j["evidence"], j["counter_evidence"]
        main, opp = (neg, pos) if direction == "不利" else (pos, neg)
        tag = "·败方" if j["direction"] in ("支持", "不利") and direction in ("支持", "不利") \
            and j["direction"] != direction else ""
        ev += [f"[{j['route']}] {e}" for e in main]
        cev += [f"[{j['route']}{tag}] {e}" for e in opp]
        if tag and j["strength"] >= 2:
            strength = max(0, strength - 1)
            uncertainty.append(f"{j['route']}路线强反证，综合强度降1档")
        if j.get("conditional"):
            uncertainty.append(f"{j['route']}路线反证占比≥60%，条件方向")
        if j.get("degraded"):
            uncertainty.append(f"{j['route']}降级：{j['degraded']}")
    return {"topic": topic, "palace": palace_name, "direction": direction,
            "strength": strength, "score": score, "evidence": ev,
            "counter_evidence": cev, "conditional": bool(uncertainty),
            "uncertainty": "；".join(uncertainty) or None}, conflicts


def analyze(chart, age=None, year=None):
    facts = v12rules.compute(chart, age=age, year=year)
    by_name = {p["name"]: p for p in chart["palaces"]}
    topics, all_conflicts = {}, []
    for topic, palace_name in TOPICS.items():
        period = "本命"
        palace = by_name[palace_name]
        if age is not None and palace.get("decade_range") and \
                palace["decade_range"][0] <= age <= palace["decade_range"][1]:
            period = f"大限{palace['decade_range'][0]}-{palace['decade_range'][1]}岁"
        elif year is not None and year in palace.get("annual_years", []):
            period = f"流年{year}"
        judgments = [fn(chart, facts, topic, palace_name, period) for fn in ROUTES.values()]
        if period != "本命":
            judgments = [
                _judgment(j["route"], topic, palace_name, j["support"] * 1.2,
                          j["counter"] * 1.2,
                          j["evidence"] if j["direction"] != "不利" else j["counter_evidence"],
                          j["counter_evidence"] if j["direction"] != "不利" else j["evidence"],
                          period, j["degraded"],
                          undetermined=j["direction"] == "无法确定")
                if j["direction"] != "无法确定" else j for j in judgments]
            for j in judgments:
                if j["route"] == "feixing" and j["degraded"]:
                    j["strength"] = min(j["strength"], 1)
        synth, conflicts = synthesize(topic, palace_name, judgments)
        synth["period"] = period
        topics[topic] = {"routes": judgments, "synthesis": synth}
        all_conflicts += conflicts
    return {"schema_version": "v13-1", "topics": topics, "conflicts": all_conflicts,
            "degraded": facts["degraded"],
            "note": "后台判断账本；权重为启发式，未经预测有效性验证"}


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    age = year = None
    args = argv[2:]
    while args:
        if args[0] == "--age":
            age = int(args[1]); args = args[2:]
        elif args[0] == "--year":
            year = int(args[1]); args = args[2:]
        else:
            print(f"未知参数 {args[0]}"); return 2
    chart = json.load(open(argv[1], encoding="utf-8"))
    print(json.dumps(analyze(chart, age, year), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
