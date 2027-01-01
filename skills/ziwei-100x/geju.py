"""X2 简化结构信号引擎原型（非完整格局成立/破格判定）：谓词可执行可追溯，传统通例启发式，未经预测有效性验证。缺地支/亮度字段的规则不在此列。"""
# (名称, 条件函数名, 说明) 条件在 RULES 中以特征谓词表达
def _in(feat, star, pals): return feat["star_palace"].get(star) in pals
def _same(feat, a, b): return feat["star_palace"].get(a) == feat["star_palace"].get(b) and feat["star_palace"].get(a) is not None
def _tr(feat, star, t): return feat["transforms"].get(star) == t
def _empty(feat, pal): return not feat["palace_stars"].get(pal)

RULES = [
    ("紫府同宫", lambda f: _same(f, "紫微", "天府"), "紫微天府同宫"),
    ("紫杀同宫", lambda f: _same(f, "紫微", "七杀"), "紫微七杀同宫"),
    ("府相朝垣", lambda f: _in(f, "天府", ["命宫"]) and _in(f, "天相", ["迁移宫", "财帛宫", "官禄宫"]), "天府守命天相朝"),
    ("日月并明", lambda f: _in(f, "太阳", ["命宫", "迁移宫"]) and _in(f, "太阴", ["命宫", "迁移宫"]), "日月居命迁"),
    ("日照雷门", lambda f: _in(f, "太阳", ["命宫"]) and _same(f, "太阳", "天梁"), "太阳天梁同宫守命"),
    ("月朗天门", lambda f: _in(f, "太阴", ["命宫"]) and _same(f, "太阴", "天机"), "太阴天机同宫守命"),
    ("杀破狼", lambda f: all(_in(f, s, ["命宫", "迁移宫", "财帛宫", "官禄宫"]) for s in ["七杀", "破军", "贪狼"]), "杀破狼居三方四正"),
    ("机月同梁", lambda f: all(_in(f, s, ["命宫", "迁移宫", "财帛宫", "官禄宫"]) for s in ["天机", "太阴", "天同", "天梁"]), "机月同梁居三方"),
    ("廉贞清白", lambda f: _in(f, "廉贞", ["命宫"]) and not _tr(f, "廉贞", "忌"), "廉贞守命无化忌"),
    ("武曲化忌破财", lambda f: _tr(f, "武曲", "忌"), "武曲化忌（破格信号）"),
    ("太阳化忌", lambda f: _tr(f, "太阳", "忌"), "太阳化忌（破格信号）"),
    ("巨门化忌", lambda f: _tr(f, "巨门", "忌"), "巨门化忌（破格信号）"),
    ("禄马交驰", lambda f: _tr(f, "贪狼", "禄") or _tr(f, "武曲", "禄"), "禄星动（简化）"),
    ("科权禄夹", lambda f: sum(1 for t in f["transforms"].values() if t in "禄权科") >= 3, "三吉化齐（简化）"),
    ("命宫空宫", lambda f: _empty(f, "命宫"), "命宫无主星借对宫"),
    ("财官双美", lambda f: bool(f["palace_stars"].get("财帛宫")) and bool(f["palace_stars"].get("官禄宫")), "财官有主星"),
]

def evaluate(feat):
    hits = []
    for name, cond, desc in RULES:
        try:
            if cond(feat):
                hits.append({"pattern": name, "desc": desc, "hit": True})
        except Exception as e:
            hits.append({"pattern": name, "error": str(e), "hit": False})
    return hits
