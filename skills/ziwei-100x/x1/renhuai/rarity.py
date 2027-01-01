"""特征稀有度查询（C级枚举样本：单甲子分片 8,640 盘）。

用法: 100x-venv/bin/python rarity.py 紫微@命宫 空宫@命宫 化忌@官禄宫 五行局:水二局
     100x-venv/bin/python rarity.py --top 20        # 最常见特征
     100x-venv/bin/python rarity.py --combo 紫微@命宫 天府@命宫  # 组合共现
注: 单分片固定年干支(戊寅)，生年四化星固定，跨分片稀有度需全量60片校准。
"""
import os, sys
import duckdb

DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "renhuai_sample.duckdb")

def rarity(con, feature):
    total = con.execute("SELECT count(*) FROM charts").fetchone()[0]
    row = con.execute("SELECT cnt FROM feature_freq WHERE feature=?", [feature]).fetchone()
    cnt = row[0] if row else 0
    return {"feature": feature, "count": cnt, "total": total,
            "pct": round(100 * cnt / total, 3) if total else 0}

def combo(con, features):
    total = con.execute("SELECT count(*) FROM charts").fetchone()[0]
    cond = " AND ".join("list_contains(features, ?)" for _ in features)
    cnt = con.execute(f"SELECT count(*) FROM charts WHERE {cond}", features).fetchone()[0]
    return {"features": features, "count": cnt, "total": total,
            "pct": round(100 * cnt / total, 3) if total else 0}

if __name__ == "__main__":
    con = duckdb.connect(DB, read_only=True)
    args = sys.argv[1:]
    if args[:1] == ["--top"]:
        n = int(args[1]) if len(args) > 1 else 20
        total = con.execute("SELECT count(*) FROM charts").fetchone()[0]
        for f, c in con.execute(
                "SELECT feature, cnt FROM feature_freq ORDER BY cnt DESC LIMIT ?", [n]).fetchall():
            print(f"{f}\t{c}/{total}\t{100*c/total:.2f}%")
    elif args[:1] == ["--combo"]:
        print(combo(con, args[1:]))
    else:
        for f in args:
            print(rarity(con, f))
    con.close()
