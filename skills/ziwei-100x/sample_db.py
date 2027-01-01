"""X1 命盘样本库（C级结构枚举）：14主星宫位排列的确定性抽样 + DuckDB/Parquet 查询。

说明：真实全量库（Renhuai123 518,400盘）整合需处理第三方数据，待安全批准后接入；
本样本库以结构排列枚举验证稀有度/相似检索管线，数据等级 C，不作真实命盘宣称。
"""
import random, json, os
from features import PALACES, MAIN_STARS, feature_keys

def gen_sample(n=5000, seed=42):
    rng = random.Random(seed)
    rows = []
    for i in range(n):
        # 14主星随机分配12宫（允许同宫/空宫），四化随机4星
        sp = {s: rng.choice(PALACES) for s in MAIN_STARS}
        ps = {p: [s for s in MAIN_STARS if sp[s] == p] for p in PALACES}
        tr = dict(zip(rng.sample(MAIN_STARS, 4), ["禄", "权", "科", "忌"]))
        feat = {"star_palace": sp, "palace_stars": ps, "transforms": tr, "wuxingju": None}
        rows.append({"id": i, "features": sorted(feature_keys(feat)), "star_palace": sp, "transforms": tr})
    return rows

def build_db(rows, path):
    import duckdb
    con = duckdb.connect(path)
    con.execute("CREATE OR REPLACE TABLE charts(id INTEGER, features VARCHAR[], star_palace JSON, transforms JSON)")
    con.execute("BEGIN")
    for r in rows:
        con.execute("INSERT INTO charts VALUES (?,?,?,?)",
                    [r["id"], r["features"], json.dumps(r["star_palace"], ensure_ascii=False),
                     json.dumps(r["transforms"], ensure_ascii=False)])
    con.execute("COMMIT")
    con.execute("CREATE OR REPLACE TABLE feature_freq AS SELECT unnest(features) AS feature, count(*) AS cnt FROM charts GROUP BY 1")
    total = con.execute("SELECT count(*) FROM charts").fetchone()[0]
    con.close()
    return total

def rarity(db_path, feature):
    import duckdb
    con = duckdb.connect(db_path, read_only=True)
    total = con.execute("SELECT count(*) FROM charts").fetchone()[0]
    row = con.execute("SELECT cnt FROM feature_freq WHERE feature=?", [feature]).fetchone()
    con.close()
    cnt = row[0] if row else 0
    return {"feature": feature, "count": cnt, "total": total, "pct": round(100 * cnt / total, 3) if total else 0}

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    rows = gen_sample()
    total = build_db(rows, os.path.join(here, "x1", "sample.duckdb"))
    print("charts:", total)
    for f in ["紫微@命宫", "天府+紫微@命宫", "空宫@命宫"]:
        print(rarity(os.path.join(here, "x1", "sample.duckdb"), f))
