#!/usr/bin/env python3
"""V12 模块 A：程序化规则计算（只算结构事实，不产生吉凶断言）。

输入为 parser.py 输出的结构化命盘（兼容 V11.1 interfaces.md）。
计算项: 三方四正宫位关系、生年四化落宫、自化检测(文本明示 vs 宫干推算)、
大限/流年宫位定位与宫干/流年干四化落宫、信号强度原始计数、结构校验。
缺失字段对应项返回 None 并记入 degraded, 不补造。
用法: python3 rules.py <chart.json> [--age N] [--year YYYY]
"""
import json
import sys

BRANCHES = "子丑寅卯辰巳午未申酉戌亥"
STEMS = "甲乙丙丁戊己庚辛壬癸"
# 十干四化表: 干 -> (化禄, 化权, 化科, 化忌) 星名
STEM_TRANSFORMS = {
    "甲": ("廉贞", "破军", "武曲", "太阳"),
    "乙": ("天机", "天梁", "紫微", "太阴"),
    "丙": ("天同", "天机", "文昌", "廉贞"),
    "丁": ("太阴", "天同", "天机", "巨门"),
    "戊": ("贪狼", "太阴", "右弼", "天机"),
    "己": ("武曲", "贪狼", "天梁", "文曲"),
    "庚": ("太阳", "武曲", "太阴", "天同"),
    "辛": ("巨门", "太阳", "文曲", "文昌"),
    "壬": ("天梁", "紫微", "左辅", "武曲"),
    "癸": ("破军", "巨门", "太阴", "贪狼"),
}
TRANSFORM_NAMES = ("禄", "权", "科", "忌")
TRANSFORM_KEYS = ("lu", "quan", "ke", "ji")


def _by_branch(chart):
    return {p["branch"]: p for p in chart["palaces"] if p.get("branch")}


def _by_name(chart):
    return {p["name"]: p for p in chart["palaces"]}


def star_locations(chart):
    """星名 -> {palace, branch, kind: major|minor}（同名多现保留首个, 校验另报）。"""
    loc = {}
    for palace in chart["palaces"]:
        for kind in ("major_stars", "minor_stars"):
            for star in palace.get(kind, []):
                loc.setdefault(star["name"], {
                    "palace": palace["name"], "branch": palace.get("branch"),
                    "kind": "major" if kind == "major_stars" else "minor"})
    return loc


def sanfang_sizheng(chart):
    """每宫的三方四正: 本宫 + 对宫(+6) + 三合两宫(±4), 按地支定位。"""
    by_branch = _by_branch(chart)
    result = {}
    for palace in chart["palaces"]:
        branch = palace.get("branch")
        if not branch:
            result[palace["name"]] = None
            continue
        i = BRANCHES.index(branch)
        def name_at(offset):
            p = by_branch.get(BRANCHES[(i + offset) % 12])
            return p["name"] if p else None
        result[palace["name"]] = {
            "self": palace["name"], "branch": branch,
            "opposite": name_at(6),
            "trines": [name_at(4), name_at(-4)],
        }
    return result


def transform_landings(chart, star_names):
    """给定 (禄,权,科,忌) 星名序列 -> 各化落宫; 星名缺失或未定位为 None。"""
    loc = star_locations(chart)
    out = {}
    for key, tr, star in zip(TRANSFORM_KEYS, TRANSFORM_NAMES, star_names):
        if not star:
            out[key] = None
        elif star in loc:
            out[key] = {"transform": tr, "star": star,
                        "palace": loc[star]["palace"], "branch": loc[star]["branch"]}
        else:
            out[key] = {"transform": tr, "star": star, "palace": None, "branch": None}
    return out


def birth_transform_landings(chart):
    bt = chart.get("birth_transforms", {})
    return transform_landings(chart, [bt.get(k) for k in TRANSFORM_KEYS])


def self_transforms(chart):
    """自化检测: 文本明示(parsed) vs 宫干推算(computed) vs 差异。

    推算口径(飞星): 宫干四化星落本宫=离心自化; 对宫宫干四化星落本宫=向心自化。
    宫干缺失的宫位不推算, 记入 not_computable。
    """
    by_branch = _by_branch(chart)
    loc = star_locations(chart)
    parsed, computed, not_computable = [], [], []
    for palace in chart["palaces"]:
        for st in palace.get("self_transform", []):
            parsed.append({"palace": palace["name"], "star": st["star"],
                           "transform": st["transform"], "direction": st.get("direction")})
    for palace in chart["palaces"]:
        stem, branch = palace.get("stem"), palace.get("branch")
        if not stem or not branch:
            if palace.get("present"):
                not_computable.append(palace["name"])
            continue
        i = BRANCHES.index(branch)
        opposite = by_branch.get(BRANCHES[(i + 6) % 12])
        for direction, source in (("离心", palace), ("向心", opposite)):
            if not source or not source.get("stem"):
                continue
            for tr, star in zip(TRANSFORM_NAMES, STEM_TRANSFORMS[source["stem"]]):
                if loc.get(star, {}).get("palace") == palace["name"]:
                    computed.append({
                        "palace": palace["name"], "star": star, "transform": tr,
                        "direction": direction,
                        "source_palace": source["name"], "source_stem": source["stem"]})
    def matches(a, b):
        # 方向纳入比较: 明示方向与推算相反即不一致;
        # 明示未给方向(None)只表示未明示, 与任一推算方向不构成冲突。
        if (a["palace"], a["star"], a["transform"]) != \
                (b["palace"], b["star"], b["transform"]):
            return False
        return a.get("direction") is None or b.get("direction") is None \
            or a["direction"] == b["direction"]
    discrepancies = (
        [{"type": "parsed_not_computed", **p} for p in parsed
         if not any(matches(p, c) for c in computed)] +
        [{"type": "computed_not_parsed", **c} for c in computed
         if not any(matches(p, c) for p in parsed)])
    return {"parsed": parsed, "computed": computed,
            "discrepancies": discrepancies, "not_computable": not_computable}


def decade_at_age(chart, age):
    """按年龄定位大限宫; 无覆盖返回 None。附该宫宫干四化落宫。"""
    for palace in chart["palaces"]:
        rng = palace.get("decade_range")
        if rng and rng[0] <= age <= rng[1]:
            result = {"age": age, "palace": palace["name"],
                      "branch": palace.get("branch"), "decade_range": rng,
                      "stem": palace.get("stem"), "transform_landings": None}
            if palace.get("stem"):
                result["transform_landings"] = transform_landings(
                    chart, STEM_TRANSFORMS[palace["stem"]])
            return result
    return None


def year_stem_branch(year):
    """公历年份干支: 2024=甲辰。"""
    return STEMS[(year - 4) % 10], BRANCHES[(year - 4) % 12]


def annual_at_year(chart, year):
    """流年定位: 流年命宫在流年地支宫(通例); 与文本 annual_years 标注交叉核对;
    附流年干四化落宫。"""
    stem, branch = year_stem_branch(year)
    by_branch = _by_branch(chart)
    by_annual = [p["name"] for p in chart["palaces"] if year in p.get("annual_years", [])]
    palace = by_branch.get(branch)
    return {
        "year": year, "stem": stem, "branch": branch,
        "palace_by_branch": palace["name"] if palace else None,
        "palace_by_annual_years": by_annual,
        "consistent": (palace["name"] in by_annual) if (palace and by_annual) else None,
        "transform_landings": transform_landings(chart, STEM_TRANSFORMS[stem]),
    }


def signal_counts(chart):
    """信号强度原始计数: 只计数, 不合成分数, 不含吉凶判断。"""
    by_name = _by_name(chart)
    sf = sanfang_sizheng(chart)
    per_palace, brightness_counts, transform_counts = {}, {}, {}
    empty_palaces = []
    for palace in chart["palaces"]:
        majors, minors = palace.get("major_stars", []), palace.get("minor_stars", [])
        if palace.get("present") and not majors:
            empty_palaces.append(palace["name"])
        for star in majors + minors:
            if star.get("brightness"):
                brightness_counts[star["brightness"]] = \
                    brightness_counts.get(star["brightness"], 0) + 1
            if star.get("transform"):
                transform_counts[star["transform"]] = \
                    transform_counts.get(star["transform"], 0) + 1
        group = sf.get(palace["name"])
        group_names = ([group["self"], group["opposite"]] + group["trines"]) if group else []
        group_majors = sum(len(by_name[n]["major_stars"]) for n in group_names if n in by_name)
        group_minors = sum(len(by_name[n]["minor_stars"]) for n in group_names if n in by_name)
        per_palace[palace["name"]] = {
            "major_count": len(majors), "minor_count": len(minors),
            "self_transform_count": len(palace.get("self_transform", [])),
            "sanfang_sizheng_major_count": group_majors if group else None,
            "sanfang_sizheng_minor_count": group_minors if group else None,
        }
    return {"per_palace": per_palace, "brightness_counts": brightness_counts,
            "birth_transform_annotation_counts": transform_counts,
            "empty_palaces": empty_palaces,
            "total_major_stars": sum(len(p.get("major_stars", [])) for p in chart["palaces"]),
            "total_minor_stars": sum(len(p.get("minor_stars", [])) for p in chart["palaces"])}


def validate(chart):
    """结构一致性校验, 返回问题列表(事实描述, 非吉凶判断)。"""
    issues = []
    branches = [p["branch"] for p in chart["palaces"] if p.get("branch")]
    if len(branches) != len(set(branches)):
        issues.append("地支重复: " + ",".join(sorted({b for b in branches if branches.count(b) > 1})))
    seen = {}
    for palace in chart["palaces"]:
        for star in palace.get("major_stars", []) + palace.get("minor_stars", []):
            if star["name"] in seen:
                issues.append(f"星曜重复出现: {star['name']}({seen[star['name']]}/{palace['name']})")
            seen[star["name"]] = palace["name"]
    bt = chart.get("birth_transforms", {})
    loc = star_locations(chart)
    for key, tr in zip(TRANSFORM_KEYS, TRANSFORM_NAMES):
        star = bt.get(key)
        if star and star not in loc:
            issues.append(f"生年化{tr}星{star}未在任何宫位定位")
    ranges = sorted((p["decade_range"], p["name"]) for p in chart["palaces"]
                    if p.get("decade_range"))
    for (r1, n1), (r2, n2) in zip(ranges, ranges[1:]):
        if r2[0] <= r1[1]:
            issues.append(f"大限区间重叠: {n1}{r1} 与 {n2}{r2}")
    ming = _by_name(chart).get("命宫", {})
    if chart.get("ming_gong") and ming.get("branch") and chart["ming_gong"] != ming["branch"]:
        issues.append(f"ming_gong({chart['ming_gong']})与命宫宫块地支({ming['branch']})不一致")
    return issues


def compute(chart, age=None, year=None):
    degraded = list(chart.get("completeness", {}).get("degraded_conclusions", []))
    result = {
        "sanfang_sizheng": sanfang_sizheng(chart),
        "birth_transform_landings": birth_transform_landings(chart),
        "self_transforms": self_transforms(chart),
        "decade": decade_at_age(chart, age) if age is not None else None,
        "annual": annual_at_year(chart, year) if year is not None else None,
        "counts": signal_counts(chart),
        "validation_issues": validate(chart),
        "degraded": degraded,
    }
    if age is not None and result["decade"] is None:
        result["degraded"] = degraded + [f"年龄{age}无大限区间覆盖, 大限定位不可计算"]
    return result


def main(argv):
    if len(argv) < 2:
        print("用法: python3 rules.py <chart.json> [--age N] [--year YYYY]", file=sys.stderr)
        return 2
    with open(argv[1], encoding="utf-8") as fh:
        chart = json.load(fh)
    age = year = None
    args = argv[2:]
    for i, arg in enumerate(args):
        if arg == "--age":
            age = int(args[i + 1])
        elif arg == "--year":
            year = int(args[i + 1])
    print(json.dumps(compute(chart, age=age, year=year), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
