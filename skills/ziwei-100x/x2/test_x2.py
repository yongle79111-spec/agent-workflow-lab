"""X2 引擎自测：成立/破格/夹宫/降级/空输入。运行：python3 test_x2.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from engine import evaluate, RULES
from features import chart_features

def feat(sp, tr=None, br=None, pb=None, ps=None):
    return {"star_palace": sp, "palace_stars": ps or {"命宫": ["紫微"]},
            "transforms": tr or {}, "brightness": br or {},
            "palace_branch": pb or {}}

def names(hits):
    return [h["pattern"] for h in hits]

# 1 紫府同宫 + 破格（煞会三方）
h = evaluate(feat({"紫微": "命宫", "天府": "命宫", "擎羊": "财帛宫"}))
assert "紫府同宫" in names(h)
zf = [x for x in h if x["pattern"] == "紫府同宫"][0]
assert zf["broken"] and "擎羊" in zf["breaking"][0], zf

# 2 君臣庆会成立无破格
h = evaluate(feat({"紫微": "命宫", "左辅": "财帛宫", "右弼": "官禄宫"}))
jc = [x for x in h if x["pattern"] == "君臣庆会"][0]
assert not jc["broken"] and jc["bonus"], jc

# 3 夹命：辅弼居命宫两邻（父母/兄弟），同侧不算夹
h = evaluate(feat({"左辅": "父母宫", "右弼": "兄弟宫"}))
assert "左右夹命" in names(h)
h = evaluate(feat({"左辅": "父母宫", "右弼": "父母宫"}))
assert "左右夹命" not in names(h)

# 4 日月并明亮度未知降级标注，不猜落陷；双落陷触发反背
h = evaluate(feat({"太阳": "命宫", "太阴": "迁移宫"}))
ry = [x for x in h if x["pattern"] == "日月并明"][0]
assert "亮度未知" in (ry["variant"] or "") and not ry["broken"], ry
h = evaluate(feat({"太阳": "命宫", "太阴": "迁移宫"},
                  br={"太阳": "陷", "太阴": "不"}))
assert "日月反背" in names(h)

# 5 三奇加会需禄权科齐会三方，缺一不成立
sp = {"武曲": "命宫", "贪狼": "财帛宫", "太阳": "官禄宫"}
h = evaluate(feat(sp, tr={"武曲": "禄", "贪狼": "权", "太阳": "科"}))
assert "三奇加会" in names(h)
h = evaluate(feat(sp, tr={"武曲": "禄", "贪狼": "权"}))
assert "三奇加会" not in names(h)

# 6 命无正曜与空输入不崩溃
h = evaluate(feat({}, ps={"命宫": []}))
assert "命无正曜" in names(h)
assert isinstance(evaluate({}), list) and isinstance(evaluate(None), list)

# 7 英星入庙需地支，缺地支不成立（不补造）
assert "英星入庙" not in names(evaluate(feat({"破军": "命宫"})))
assert "英星入庙" in names(evaluate(
    feat({"破军": "命宫"}, pb={"命宫": "午"})))

# 8 V16 parser 形态经 features 适配（合成盘，C 级）
chart = {"palaces": [
    {"name": "命宫", "major_stars": [{"name": "紫微"}, {"name": "天府"}],
     "minor_stars": [{"name": "左辅"}]},
    {"name": "财帛宫", "major_stars": [{"name": "武曲", "transform": "禄"}],
     "minor_stars": []}]}
h = evaluate(chart_features(chart))
assert "紫府同宫" in names(h), h

print(f"X2 OK rules={len(RULES)} tests=8")
