#!/usr/bin/env python3
"""100X X4：多流派独立推演融合 + 大限/流年时间分层。

来源（各自独立出判断，再融合）：
- v16     V16 冻结引擎综合结论（其内部含三合/飞星/格局三路线）
- sanhe   三合路线（V13/V16 route_sanhe）
- feixing 飞星路线增强版：生年四化+自化（本命层）/大限宫干四化（大限层）
          /流年干四化（流年层）分别入证据——修复 V16 名义执行缺陷：
          V16 rules.compute 算了 decade/annual transform_landings，
          但 engine.analyze 从未引用，时段仅 support×1.2 缩放。
- geju_x2 X2 格局引擎（29 规则，成立/破格/加分三层）

融合纪律：
- 禁简单投票：按证据权重加权，不按来源个数计票。
- 同源不重复计证据：每条证据带 provenance（来源谱系组）与 evidence_key；
  同 key 同谱系只计一次（取最大权重）；v16 与 sanhe/feixing 同源
  （同一引擎代码与规则表），其证据与子路线证据去重。
- 冲突分层保留：同层方向相反 -> 保留分歧不强行裁决；
  跨层相反（长期 vs 阶段）-> 标注阶段差异，不互相抵消。
- 缺失降级不补造：无年龄/年份或定位失败，相应层记 degraded 不出判断。

权重为启发式，未经预测有效性验证，不宣称准确率。
"""
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(_HERE)))  # ziwei-harness
for _p in (os.path.join(_ROOT, "results/v16/ziwei-v16"),
           os.path.join(_ROOT, "results/100x"),
           os.path.join(_ROOT, "results/100x/x2")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import importlib.util               # noqa: E402


def _load(name, relpath):
    spec = importlib.util.spec_from_file_location(
        name, os.path.join(_ROOT, relpath))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


# V16 engine 内部 `import rules`，先以原名注册 rules 再加载
v12rules = _load("rules", "results/v16/ziwei-v16/rules.py")
v16engine = _load("v16_engine", "results/v16/ziwei-v16/engine.py")
feat_mod = _load("features", "results/100x/features.py")
engine_x2 = _load("engine_x2", "results/100x/x2/engine.py")

TOPICS = v16engine.TOPICS
LAYERS = ("本命", "大限", "流年")
# 来源谱系组：同组证据去重。v16 综合与其子路线同源；x2 格局规则独立谱系
# （规则表借鉴 x-iztro/zhenyi，与 V16 格局子集同源于传统格局名，
#  故 geju 证据 key 与 x2 同名格局去重，见 _evidence_key）。
PROVENANCE = {"v16": "v16-engine", "sanhe": "v16-engine",
              "feixing": "v16-engine", "geju_x2": "x2-geju"}
SOURCE_WEIGHT = {"v16": 1.0, "sanhe": 0.8, "feixing": 1.0, "geju_x2": 0.9}
LAYER_WEIGHT = {"本命": 1.0, "大限": 0.9, "流年": 0.7}
T_VALUE = {"禄": 2.0, "权": 1.5, "科": 1.0, "忌": -2.5}


def _judgment(source, topic, palace, layer, support, counter,
              evidence, counter_evidence, conditions=None, degraded=None):
    net = support - counter
    if support == 0 and counter == 0:
        direction = "无法确定"
    elif abs(net) < 0.5:
        direction = "混合"
    else:
        direction = "支持" if net > 0 else "不利"
    return {"source": source, "provenance": PROVENANCE[source],
            "topic": topic, "palace": palace, "layer": layer,
            "direction": direction, "support": round(support, 3),
            "counter": round(counter, 3), "net": round(net, 3),
            "evidence": evidence, "counter_evidence": counter_evidence,
            "conditions": conditions or [], "degraded": degraded,
            "evidence_grade": "C-结构推演（启发式，未经预测有效性验证）"}


def _evidence_key(item):
    """证据去重键：仅当尾段可解析为数值时剥离，否则保留全文防误删不同事实。"""
    head, sep, tail = item.rpartition(" ")
    if sep:
        try:
            float(tail)
            return head
        except ValueError:
            pass
    return item


def _dedup_group(judgment, item):
    """格局证据跨谱系共享：V16 格局子集与 X2 同源于传统格局名，
    同名格局证据只计一次；其余按来源谱系组。"""
    if item.startswith("格局"):
        return "geju-shared"
    return judgment["provenance"]


def _topic_weights(chart, facts, palace_name):
    wp = v16engine._weighted_palaces(chart, facts, palace_name)
    if wp is None:
        return None
    return {p["name"]: w for p, w, _ in wp if w > 0}


def feixing_layer(chart, facts, topic, palace_name, layer):
    """飞星分层：本命=生年四化+自化；大限=大限宫干四化；流年=流年干四化。"""
    weights = _topic_weights(chart, facts, palace_name)
    if weights is None:
        return _judgment("feixing", topic, palace_name, layer, 0, 0, [], [],
                         degraded="主题宫缺失或地支缺失")
    support = counter = 0.0
    ev, cev = [], []
    if layer == "本命":
        landings, label = facts["birth_transform_landings"], "生年"
    elif layer == "大限":
        dec = facts.get("decade")
        if not dec or not dec.get("transform_landings"):
            return _judgment("feixing", topic, palace_name, layer, 0, 0, [], [],
                             degraded="大限定位或宫干缺失，大限四化不可计算")
        landings, label = dec["transform_landings"], f"大限{dec['palace']}宫干"
    else:
        ann = facts.get("annual")
        if not ann:
            return _judgment("feixing", topic, palace_name, layer, 0, 0, [], [],
                             degraded="未提供年份，流年四化不可计算")
        landings, label = ann.get("transform_landings") or {}, f"流年{ann['year']}{ann['stem']}干"
    missing = [k for k in ("lu", "quan", "ke", "ji")
               if not landings.get(k) or not landings[k].get("palace")]
    degraded = None
    if missing:
        degraded = f"{label}四化落点缺失{len(missing)}/4，证据不完整"
    for landing in landings.values():
        if not landing or landing.get("palace") not in weights:
            continue
        v = T_VALUE[landing["transform"]] * weights[landing["palace"]]
        item = (f"{label}{landing['star']}化{landing['transform']}"
                f"入{landing['palace']} {v:+.2f}")
        if v > 0:
            support += v; ev.append(item)
        else:
            counter += -v; cev.append(item)
    if layer == "本命":
        for st in facts["self_transforms"]["computed"]:
            if st["palace"] != palace_name:
                continue
            v = v16engine.SELF_T[st["transform"]]
            if st["direction"] == "向心":
                v = -v * 0.7
            item = f"{palace_name}{st['star']}{st['direction']}自化{st['transform']} {v:+.2f}"
            if v > 0:
                support += v; ev.append(item)
            else:
                counter += -v; cev.append(item)
    return _judgment("feixing", topic, palace_name, layer,
                     support, counter, ev, cev, degraded=degraded)


def geju_x2_judgments(chart, topic, palace_name):
    """X2 格局命中映射到主题：格局宫位在主题三方四正内才计入。"""
    feat = feat_mod.chart_features(chart)
    feat["brightness"] = {s["name"]: s["brightness"]
                          for p in chart["palaces"]
                          for s in p.get("major_stars", []) + p.get("minor_stars", [])
                          if s.get("brightness")}
    feat["palace_branch"] = {p["name"]: p.get("branch") for p in chart["palaces"]}
    hits = [h for h in engine_x2.evaluate(feat) if not h.get("error")]
    by_name = {p["name"]: p for p in chart["palaces"]}
    branch = by_name.get(palace_name, {}).get("branch")
    scope = {palace_name}
    if branch:
        i = v12rules.BRANCHES.index(branch)
        by_branch = {p["branch"]: p["name"] for p in chart["palaces"] if p.get("branch")}
        scope |= {by_branch.get(v12rules.BRANCHES[(i + o) % 12])
                  for o in (6, 4, -4)} - {None}
    support = counter = 0.0
    ev, cev = [], []
    for h in hits:
        if h.get("palace") not in scope:
            continue
        if h.get("broken"):
            counter += 1.0
            cev.append(f"格局{h['pattern']}破格（{';'.join(h['breaking'])}） -1.00")
        else:
            v = 1.0 + 0.3 * len(h.get("bonus") or [])
            support += v
            ev.append(f"格局{h['pattern']}成立 {v:+.2f}")
    return _judgment("geju_x2", topic, palace_name, "本命",
                     support, counter, ev, cev)


def collect(chart, age=None, year=None):
    """四来源独立推演。返回 {topic: [judgment...]} 与 facts。"""
    facts = v12rules.compute(chart, age=age, year=year)
    v16 = v16engine.analyze(chart, age=age, year=year)
    out = {}
    for topic, palace_name in TOPICS.items():
        js = []
        synth = v16["topics"][topic]["synthesis"]
        score = synth.get("score", 0.0)
        j = _judgment(
            "v16", topic, palace_name, "本命",
            max(score, 0), max(-score, 0),
            list(synth.get("evidence", [])), list(synth.get("counter_evidence", [])),
            degraded=synth.get("degraded"))
        j["direction"] = synth.get("direction", j["direction"])
        js.append(j)
        sanhe = v16engine.route_sanhe(chart, facts, topic, palace_name, "本命")
        js.append(_judgment("sanhe", topic, palace_name, "本命",
                            sanhe["support"], sanhe["counter"],
                            sanhe["evidence"], sanhe["counter_evidence"],
                            degraded=sanhe.get("degraded")))
        for layer in LAYERS:
            js.append(feixing_layer(chart, facts, topic, palace_name, layer))
        js.append(geju_x2_judgments(chart, topic, palace_name))
        out[topic] = js
    return out, facts


def fuse(judgments):
    """证据级融合：同谱系同证据去重（取最大权重），分层保留冲突。

    返回每层 {direction, support, counter, evidence, counter_evidence,
    sources, conflicts} 与跨层说明。不按来源个数投票。
    """
    layers = {}
    for layer in LAYERS:
        js = [j for j in judgments if j["layer"] == layer]
        seen = {}  # (provenance, evidence_key, sign) -> (weight, item)
        for j in js:
            w = SOURCE_WEIGHT[j["source"]] * LAYER_WEIGHT[layer]
            for sign, items in ((1, j["evidence"]), (-1, j["counter_evidence"])):
                for item in items:
                    # 数值从证据后缀解析；无数值按 1.0
                    try:
                        val = abs(float(item.rsplit(" ", 1)[1]))
                    except (IndexError, ValueError):
                        val = 1.0
                    key = (_dedup_group(j, item), _evidence_key(item), sign)
                    weighted = val * w
                    if key not in seen or weighted > seen[key][0]:
                        seen[key] = (weighted, item, j["source"])
        support = sum(v[0] for k, v in seen.items() if k[2] > 0)
        counter = sum(v[0] for k, v in seen.items() if k[2] < 0)
        dirs = {j["source"]: j["direction"] for j in js
                if j["direction"] in ("支持", "不利")}
        conflict = None
        if "支持" in dirs.values() and "不利" in dirs.values():
            conflict = {"type": "同层方向冲突", "layer": layer,
                        "sources": dirs, "resolution": "保留分歧，不强行裁决"}
        net = support - counter
        if support == 0 and counter == 0:
            direction = "无法确定"
        elif conflict or abs(net) < 0.5:
            direction = "混合/分歧保留"
        else:
            direction = "支持" if net > 0 else "不利"
        layers[layer] = {
            "direction": direction, "support": round(support, 3),
            "counter": round(counter, 3),
            "evidence": [v[1] for k, v in seen.items() if k[2] > 0],
            "counter_evidence": [v[1] for k, v in seen.items() if k[2] < 0],
            "sources": dirs, "conflict": conflict,
            "degraded": [j["degraded"] for j in js if j.get("degraded")],
        }
    cross = []
    for a, b in (("本命", "大限"), ("本命", "流年"), ("大限", "流年")):
        if {layers[a]["direction"], layers[b]["direction"]} == {"支持", "不利"}:
            cross.append({"type": "跨层方向差异", "layers": [a, b],
                          "note": "长期倾向与阶段表现不同，分层保留不抵消"})
    return {"layers": layers, "cross_layer": cross}


def analyze(chart, age=None, year=None):
    collected, facts = collect(chart, age=age, year=year)
    topics = {}
    for topic, js in collected.items():
        topics[topic] = {"judgments": js, "fusion": fuse(js)}
    return {"schema_version": "100x-x4-1", "topics": topics,
            "degraded": facts["degraded"],
            "note": "多来源独立推演+证据级融合；权重启发式，未经预测有效性验证"}
