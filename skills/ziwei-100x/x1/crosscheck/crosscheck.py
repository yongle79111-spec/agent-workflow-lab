#!/usr/bin/env python3
"""引擎口径对拍: 全库(Ouramic v3.2/天纪) vs 文墨/V16 口径。

V16 无自主排盘引擎(文墨为输入基准),故对拍分两层:
A. 独立规则核对: 生年四化表(V16 STEM_TRANSFORMS)、命/身宫公式、五行局纳音、
   亮度确定性与 KD-1 酉宫值 —— 直接对全库抽样行核对。
B. 格式往返: DB 行生成文墨原生树形文本 -> V16 parser 解析 -> 逐宫比对
   宫位/星曜/亮度/四化/五行局,验证 V16 侧能无损承载全库口径数据。
抽样: 60 甲子各 10 盘(确定性取样),共 600 盘。数据等级 C。
"""
import json, sys
from collections import Counter, defaultdict
from pathlib import Path

import duckdb
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "v16" / "ziwei-v16"))
from parser import parse as v16_parse          # noqa: E402
from rules import STEM_TRANSFORMS, BRANCHES, STEMS  # noqa: E402

ROOT = Path(__file__).resolve().parents[4]
DB = ROOT / "results/100x/x1/full/renhuai_full.duckdb"
PALACE_NORM = {"仆役宫": "交友宫"}  # 全库宫名 -> 文墨/V16 宫名
# 纳音五行局: 干支纳音 -> 局 (水二/木三/金四/土五/火六)
NAYIN = {}
for gz, wx in [("甲子乙丑", "金"), ("丙寅丁卯", "火"), ("戊辰己巳", "木"), ("庚午辛未", "土"),
               ("壬申癸酉", "金"), ("甲戌乙亥", "火"), ("丙子丁丑", "水"), ("戊寅己卯", "土"),
               ("庚辰辛巳", "金"), ("壬午癸未", "木"), ("甲申乙酉", "水"), ("丙戌丁亥", "土"),
               ("戊子己丑", "火"), ("庚寅辛卯", "木"), ("壬辰癸巳", "水"), ("甲午乙未", "金"),
               ("丙申丁酉", "火"), ("戊戌己亥", "木"), ("庚子辛丑", "土"), ("壬寅癸卯", "金"),
               ("甲辰乙巳", "火"), ("丙午丁未", "水"), ("戊申己酉", "土"), ("庚戌辛亥", "金"),
               ("壬子癸丑", "木"), ("甲寅乙卯", "水"), ("丙辰丁巳", "土"), ("戊午己未", "火"),
               ("庚申辛酉", "木"), ("壬戌癸亥", "水")]:
    for i in (0, 2):
        NAYIN[gz[i:i+2]] = wx
JU = {"水": "水二局", "木": "木三局", "金": "金四局", "土": "土五局", "火": "火六局"}
# 五虎遁: 年干 -> 寅宫宫干
TIGER = dict(zip("甲乙丙丁戊己庚辛壬癸", "丙戊庚壬甲丙戊庚壬甲"))


def palace_stem(year_stem, branch_idx):
    base = STEMS.index(TIGER[year_stem])
    return STEMS[(base + (branch_idx - 2) % 12) % 10]


def main():
    con = duckdb.connect(str(DB), read_only=True)
    rows = con.execute("""
        SELECT * FROM (SELECT *, row_number() OVER (PARTITION BY jz ORDER BY k) rn
                       FROM charts) WHERE rn <= 10 ORDER BY jz, k""").fetchall()
    cols = [d[0] for d in con.description]
    charts = [dict(zip(cols, r)) for r in rows]
    keys = [c["k"] for c in charts]
    stars = con.execute(
        "SELECT k,palace,branch,star,kind,brightness,sihua FROM palace_stars "
        "WHERE k IN (%s)" % ",".join("?" * len(keys)), keys).fetchall()
    by_k = defaultdict(list)
    for s in stars:
        by_k[s[0]].append(s[1:])

    diffs = Counter(); examples = defaultdict(list)
    def note(kind, ex):
        diffs[kind] += 1
        if len(examples[kind]) < 3:
            examples[kind].append(ex)

    for c in charts:
        ps = by_k[c["k"]]
        year_stem = c["jz_name"][0]
        # A1 生年四化星 vs V16 表
        got = {t: s for _, _, s, _, _, t in ps if t}
        want = dict(zip("禄权科忌", STEM_TRANSFORMS[year_stem]))
        if got != want:
            note("生年四化星不一致", f"{c['k']} {got} vs {want}")
        # A2 命/身宫公式 (寅=2 起正月顺数月; 命逆数时, 身顺数时; h=时辰序0=子)
        ming = (2 + (c["lm"] - 1) - c["h"]) % 12
        shen = (2 + (c["lm"] - 1) + c["h"]) % 12
        if ming != c["ming_branch"]:
            note("命宫地支公式不一致", f"{c['k']} 公式{BRANCHES[ming]} vs 库{BRANCHES[c['ming_branch']]}")
        if shen != c["shen_branch"]:
            note("身宫地支公式不一致", f"{c['k']} 公式{BRANCHES[shen]} vs 库{BRANCHES[c['shen_branch']]}")
        # A3 五行局纳音 (命宫干支)
        gz = palace_stem(year_stem, c["ming_branch"]) + BRANCHES[c["ming_branch"]]
        if JU[NAYIN[gz]] != c["wxj"]:
            note("五行局纳音不一致", f"{c['k']} 命宫{gz}->{JU[NAYIN[gz]]} vs 库{c['wxj']}")
        # B 格式往返
        pal = defaultdict(list)
        for palace, branch, star, kind, bright, trans in ps:
            pal[(PALACE_NORM.get(palace, palace), branch)].append((star, kind, bright, trans))
        lines = ["文墨天机紫微斗数命盘（对拍合成）",
                 f"├ 基本信息", f"│ ├ 性别：{'男' if c['g']=='male' else '女'}",
                 f"│ ├ 五行局数：{c['wxj']}",
                 f"│ ├ 命宫：{BRANCHES[c['ming_branch']]}",
                 f"│ └ 身宫：{BRANCHES[c['shen_branch']]}",
                 "├ 生年四化：" + " ".join(f"[{s}化{t}]" for t, s in want.items())]
        for (palace, branch), ss in sorted(pal.items()):
            lines.append(f"├ {palace} [{palace_stem(year_stem, BRANCHES.index(branch))}{branch}]")
            for kind, label in (("major", "主星"), ("lucky", "辅星"), ("sha", "辅星")):
                toks = [f"[{s}({b})" + (f"[化{t}]" if t else "") + "]"
                        for s, kd, b, t in ss if kd == kind]
                if toks:
                    lines.append(f"│ ├ {label}：" + " ".join(toks))
        parsed = v16_parse("\n".join(lines))
        # 比对: 逐宫主星(名+亮度+四化)
        p_by_name = {p.get("name"): p for p in parsed.get("palaces", []) if p.get("present", True)}
        for (palace, branch), ss in pal.items():
            want_major = sorted((s, b, t) for s, kd, b, t in ss if kd == "major")
            p = p_by_name.get(palace)
            if p is None:
                note("往返宫位缺失", f"{c['k']} {palace}"); continue
            got_major = sorted((s["name"], s.get("brightness"), s.get("transform"))
                               for s in p.get("major_stars", []))
            if got_major != want_major:
                note("往返主星不一致", f"{c['k']} {palace} {got_major} vs {want_major}")
            want_minor = sorted((s, b, t) for s, kd, b, t in ss if kd in ("lucky", "sha"))
            got_minor = sorted((s["name"], s.get("brightness"), s.get("transform"))
                               for s in p.get("minor_stars", []))
            if got_minor != want_minor:
                note("往返辅星不一致", f"{c['k']} {palace} {got_minor} vs {want_minor}")
            if p.get("branch") != branch:
                note("往返宫位地支不一致", f"{c['k']} {palace} {p.get('branch')} vs {branch}")
        if parsed.get("five_element_bureau") != c["wxj"]:
            note("往返五行局不一致", f"{c['k']} {parsed.get('five_element_bureau')} vs {c['wxj']}")
        if parsed.get("ming_gong") != BRANCHES[c["ming_branch"]] or \
           parsed.get("shen_gong") != BRANCHES[c["shen_branch"]]:
            note("往返命身宫不一致", f"{c['k']} {parsed.get('ming_gong')}/{parsed.get('shen_gong')}")

    # A4 亮度确定性: 全库同星同地支亮度是否唯一 + KD-1 酉宫三主星
    bright = con.execute("""
        SELECT star, branch, count(DISTINCT brightness) n,
               arg_max(brightness, brightness) b
        FROM palace_stars WHERE kind='major' GROUP BY star, branch""").fetchall()
    multi = [r for r in bright if r[2] > 1]
    kd1 = {r[0]: r[3] for r in bright if r[1] == "酉" and r[0] in ("太阴", "七杀", "太阳")}

    result = {"sample": len(charts), "diffs": dict(diffs),
              "examples": {k: v for k, v in examples.items()},
              "brightness_multi": [list(r) for r in multi], "kd1_you": kd1}
    out = Path(__file__).parent / "result.json"
    out.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
