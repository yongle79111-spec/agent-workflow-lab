"""X1 Renhuai123 final-edition 单分片结构化提取 -> DuckDB + Parquet。

只提取结构化字段（flow12 十二宫星曜/四化、daxian/liunian 元数据），
不保存解读文本（避免《天纪》原话 CC BY-NC-SA 混入，见 REPORT.md 许可分层）。
数据等级 C（程序枚举命盘）：结构统计/稀有度/覆盖率，不作真实命例验证。

用法: 100x-venv/bin/python extract.py raw/jiazi-14-wuyin.jsonl.zst
"""
import json, os, re, subprocess, sys, time
import duckdb

HERE = os.path.dirname(os.path.abspath(__file__))
STAR_RE = re.compile(r"^(.+?)(?:\((.+?)\))?(?:化([禄权科忌]))?$")

def norm_palace(p):
    return p if p.endswith("宫") else p + "宫"

def parse_star(s):
    m = STAR_RE.match(s.strip())
    return m.group(1), m.group(2), m.group(3)

def features_of(rec, palaces):
    feats = [f"五行局:{rec['wxj']}", f"命宫地支:{rec['mingBranch']}",
             f"身命同宫:{rec['mingBranch']==rec['shenBranch']}"]
    for p in palaces:
        majors = [x["star"] for x in p["stars"] if x["kind"] == "major"]
        if not majors:
            feats.append(f"空宫@{p['palace']}")
        for x in p["stars"]:
            feats.append(f"{x['star']}@{p['palace']}")
            if x["brightness"]:
                feats.append(f"{x['star']}({x['brightness']})@{p['palace']}")
            if x["sihua"]:
                feats.append(f"{x['star']}化{x['sihua']}@{p['palace']}")
                feats.append(f"化{x['sihua']}@{p['palace']}")
        if len(majors) >= 2:
            feats.append("+".join(sorted(majors)) + f"@{p['palace']}")
    return sorted(set(feats))

def main(shard):
    t0 = time.time()
    proc = subprocess.Popen(["zstd", "-dc", "--long=27", shard],
                            stdout=subprocess.PIPE, text=True, encoding="utf-8")
    charts, palace_rows = [], []
    for line in proc.stdout:
        rec = json.loads(line)
        palaces = []
        for f in rec["flow12"]:
            stars = []
            for kind in ("major", "lucky", "sha"):
                for s in f.get(kind, []):
                    name, bright, sihua = parse_star(s)
                    stars.append({"star": name, "kind": kind,
                                  "brightness": bright, "sihua": sihua})
            pal = norm_palace(f["palace"])
            palaces.append({"branch": f["branch"], "palace": pal, "stars": stars})
            for x in stars:
                palace_rows.append([rec["k"], pal, f["branch"], x["star"],
                                    x["kind"], x["brightness"], x["sihua"]])
        charts.append([
            rec["k"], rec["jz"], rec["jzName"], rec["lm"], rec["ld"], rec["h"],
            rec["g"], rec["wxj"], rec["mingBranch"], rec["shenBranch"], rec["ms"],
            features_of(rec, palaces),
            json.dumps([{ "step": d["step"], "age": d["age"], "palace": norm_palace(d["palace"])}
                        for d in rec["daxian"]], ensure_ascii=False),
            json.dumps([{k: l[k] for k in ("age", "palace", "taisuiPalace", "taisuiSihua")}
                        for l in rec["liunian"]], ensure_ascii=False),
        ])
        if len(charts) % 2000 == 0:
            print(len(charts), f"{time.time()-t0:.0f}s", flush=True)
    proc.wait()
    assert proc.returncode == 0, proc.returncode

    db = os.path.join(HERE, "renhuai_sample.duckdb")
    if os.path.exists(db):
        os.remove(db)
    import pyarrow as pa
    con = duckdb.connect(db)
    cols = ["k", "jz", "jz_name", "lm", "ld", "h", "g", "wxj", "ming_branch",
            "shen_branch", "ming_major", "features", "daxian", "liunian"]
    con.register("charts_arrow", pa.table({c: [r[i] for r in charts]
                                           for i, c in enumerate(cols)}))
    con.execute("CREATE TABLE charts AS SELECT * FROM charts_arrow")
    pcols = ["k", "palace", "branch", "star", "kind", "brightness", "sihua"]
    con.register("palace_arrow", pa.table({c: [r[i] for r in palace_rows]
                                           for i, c in enumerate(pcols)}))
    con.execute("CREATE TABLE palace_stars AS SELECT * FROM palace_arrow")
    con.execute("""CREATE TABLE feature_freq AS
        SELECT unnest(features) AS feature, count(*) AS cnt FROM charts GROUP BY 1""")
    for tbl in ("charts", "palace_stars", "feature_freq"):
        con.execute(f"COPY {tbl} TO '{os.path.join(HERE, tbl + '.parquet')}' (FORMAT PARQUET)")
    n = con.execute("SELECT count(*) FROM charts").fetchone()[0]
    nf = con.execute("SELECT count(*) FROM feature_freq").fetchone()[0]
    con.close()
    print(f"charts={n} palace_star_rows={len(palace_rows)} distinct_features={nf} "
          f"elapsed={time.time()-t0:.0f}s db={db}")

if __name__ == "__main__":
    main(sys.argv[1])
