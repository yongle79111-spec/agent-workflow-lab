"""100X X1 全库汇总：60 分片 parts -> DuckDB 全库 + feature_freq + 稀有度校准。

校验：charts=518,400、每 jz 8,640、k 唯一、palace_stars=60*241,920、
每盘主星 14。校准：全库稀有度 vs 分片14 单片口径对照（REPORT.md 引用）。
产物 renhuai_full.duckdb / feature_freq_full.parquet（gitignore，脚本可复现）。
数据等级 C（程序枚举），来源标注见 extract_full.py / ../renhuai/REPORT.md。
"""
import json, os
import duckdb

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    parts = os.path.join(HERE, "parts")
    chart_parts = sorted(f for f in os.listdir(parts) if f.startswith("charts-"))
    palace_parts = sorted(f for f in os.listdir(parts)
                           if f.startswith("palace_stars-"))
    assert len(chart_parts) == 60, len(chart_parts)
    assert len(palace_parts) == 60, len(palace_parts)
    db = os.path.join(HERE, "renhuai_full.duckdb")
    if os.path.exists(db):
        os.remove(db)
    con = duckdb.connect(db, config={"memory_limit": "2GB", "threads": 2,
                                     "temp_directory": os.path.join(HERE, ".duckdb_tmp")})
    con.execute(f"CREATE TABLE charts AS SELECT * FROM '{parts}/charts-*.parquet'")
    con.execute(
        f"CREATE TABLE palace_stars AS SELECT * FROM '{parts}/palace_stars-*.parquet'")
    con.execute("""CREATE TABLE feature_freq AS
        SELECT unnest(features) AS feature, count(*) AS cnt
        FROM charts GROUP BY 1""")
    checks = {}
    checks["charts"] = con.execute("SELECT count(*) FROM charts").fetchone()[0]
    checks["distinct_k"] = con.execute(
        "SELECT count(DISTINCT k) FROM charts").fetchone()[0]
    checks["jz_groups"] = con.execute(
        "SELECT count(*) FROM (SELECT jz FROM charts GROUP BY jz "
        "HAVING count(*) <> 8640)").fetchone()[0]
    checks["palace_rows"] = con.execute(
        "SELECT count(*) FROM palace_stars").fetchone()[0]
    checks["major_per_chart_bad"] = con.execute(
        "SELECT count(*) FROM (SELECT k FROM palace_stars WHERE kind='major' "
        "GROUP BY k HAVING count(*) <> 14)").fetchone()[0]
    checks["distinct_features"] = con.execute(
        "SELECT count(*) FROM feature_freq").fetchone()[0]
    assert checks["charts"] == 518400, checks
    assert checks["distinct_k"] == 518400, checks
    assert checks["jz_groups"] == 0, checks
    assert checks["palace_rows"] == 60 * 241920, checks
    assert checks["major_per_chart_bad"] == 0, checks
    con.execute(f"COPY feature_freq TO '{HERE}/feature_freq_full.parquet' "
                "(FORMAT PARQUET)")

    def pct(cnt, total):
        return round(100 * cnt / total, 3)

    total = checks["charts"]
    single_total = 8640
    probes = ["紫微@命宫", "空宫@命宫", "天府@命宫", "化忌@官禄宫",
              "五行局:水二局", "天府+紫微@命宫", "身命同宫:True",
              "化禄@命宫", "化权@命宫", "化科@命宫", "化忌@命宫"]
    # 单片口径：分片14 parts 现算，与旧 REPORT 数字互校
    calibration = []
    for feat in probes:
        full_cnt = con.execute(
            "SELECT cnt FROM feature_freq WHERE feature=?", [feat]).fetchone()
        full_cnt = full_cnt[0] if full_cnt else 0
        single_cnt = con.execute(
            "SELECT count(*) FROM charts WHERE jz=14 AND list_contains(features, ?)",
            [feat]).fetchone()[0]
        calibration.append({
            "feature": feat, "full_count": full_cnt, "full_pct": pct(full_cnt, total),
            "shard14_count": single_cnt,
            "shard14_pct": pct(single_cnt, single_total)})
    # 组合共现（非单特征）：紫微@命宫 + 天府@命宫
    combo_full = con.execute(
        "SELECT count(*) FROM charts WHERE list_contains(features,'紫微@命宫') "
        "AND list_contains(features,'天府@命宫')").fetchone()[0]
    combo_single = con.execute(
        "SELECT count(*) FROM charts WHERE jz=14 "
        "AND list_contains(features,'紫微@命宫') "
        "AND list_contains(features,'天府@命宫')").fetchone()[0]
    wxj = con.execute(
        "SELECT wxj, count(*) FROM charts GROUP BY wxj ORDER BY wxj").fetchall()
    top = con.execute(
        "SELECT feature, cnt FROM feature_freq ORDER BY cnt DESC LIMIT 20").fetchall()
    out = {"checks": checks, "calibration": calibration,
           "combo_ziwei_tianfu_ming": {
               "full_count": combo_full, "full_pct": pct(combo_full, total),
               "shard14_count": combo_single,
               "shard14_pct": pct(combo_single, single_total)},
           "wxj_dist": [{"wxj": w, "count": c, "pct": pct(c, total)}
                        for w, c in wxj],
           "top20": [{"feature": f, "count": c, "pct": pct(c, total)}
                     for f, c in top]}
    with open(os.path.join(HERE, "calibration.json"), "w") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    con.close()
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
