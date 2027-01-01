"""100X Alpha 演示：V16 样例盘 -> 特征稀有度 + 格局 + 相似 + 反事实。"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "v16", "ziwei-v16"))
from parser import parse
from features import chart_features, feature_keys
from sample_db import gen_sample, build_db, rarity
from geju import evaluate
from similar import nearest, counterfactual, statement_coverage

text = open(os.path.join(HERE, "..", "v16", "ziwei-v16", "samples", "native_sample.txt"), encoding="utf-8").read()
chart = parse(text)
feat = chart_features(chart)
rows = gen_sample(5000)
db = os.path.join(HERE, "x1", "sample.duckdb")
build_db(rows, db)
out = {
    "数据等级": "样例盘=合成脱敏；样本库=C级结构枚举，非真实命盘统计",
    "特征稀有度": [rarity(db, k) for k in sorted(feature_keys(feat))[:8]],
    "格局命中": evaluate(feat),
    "最相似样本": nearest(feat, rows, 3),
    "反事实": counterfactual(feat),
    "通用断语覆盖率": [statement_coverage(rows[:1000], p) for p in ["财官双美", "紫府同宫", "命宫空宫"]],
}
print(json.dumps(out, ensure_ascii=False, indent=1))
