"""100X X1 全库扩展：Renhuai123 final-edition 60 分片流式下载+结构化提取。

只提取结构化字段（flow12 十二宫星曜/四化、daxian/liunian 元数据），
不保存任何解读文本（《天纪》原话 CC BY-NC-SA，见 ../renhuai/REPORT.md）。
数据等级 C（程序枚举命盘）：结构统计/稀有度校准，不作真实命例验证。
来源标注：紫微斗数开源全量数据集 final-edition，https://github.com/Renhuai123/ziwei-doushu
作者：王多鱼AI，结构/索引 CC BY 4.0。

优化：不全量 json.loads 每盘 4.5MB 文本；只解析头部（natal 前）与尾部 flow12，
daxian/liunian 元数据用锚定正则提取（元素起始固定字段序，dxStep 可为 -1）。
与旧 extract.py 全量解析在分片 14 上逐项对拍一致后才用于全库（见 REPORT.md）。

用法:
  100x-venv/bin/python extract_full.py --shards 0-14 [--workers 1] [--keep-raw]
  100x-venv/bin/python extract_full.py --shard-file ../renhuai/raw/jiazi-14-wuyin.jsonl.zst --jz 14
断点续跑：parts/charts-XX.parquet 与 status/XX.json 均存在则跳过该分片。
下载后 SHA256 与 MANIFEST 核对，不符则失败不提取；提取成功后删除原始分片。
"""
import argparse, hashlib, json, os, re, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor, as_completed

HERE = os.path.dirname(os.path.abspath(__file__))
MANIFEST = os.path.join(HERE, "..", "renhuai", "MANIFEST.json")
if not os.path.exists(MANIFEST):  # PC 独立目录运行时 MANIFEST 与脚本同目录
    MANIFEST = os.path.join(HERE, "MANIFEST.json")
BASE_URL = "https://github.com/Renhuai123/ziwei-doushu/releases/download/final-edition/"
STAR_RE = re.compile(r"^(.+?)(?:\((.+?)\))?(?:化([禄权科忌]))?$")
DX_RE = re.compile(rb'\{"step":(\d+),"age":\[(\d+),(\d+)\],"b":\d+,"palace":"([^"]+)","c":\{')
LN_RE = re.compile(
    rb'\{"age":(\d+),"b":\d+,"palace":"([^"]+)","dxStep":-?\d+,'
    rb'"taisuiBranch":\d+,"taisuiBranchName":"[^"]*","taisuiPalace":"([^"]+)",'
    rb'"taisuiStem":\d+,"taisuiStemName":"[^"]*","taisuiSihua":(\[[^\]]*\]|"[^"]*"|null),"c":\{')


def norm_palace(p):
    return p if p.endswith("宫") else p + "宫"


def parse_star(s):
    m = STAR_RE.match(s.strip())
    return m.group(1), m.group(2), m.group(3)


def features_of(head, palaces):
    feats = [f"五行局:{head['wxj']}", f"命宫地支:{head['mingBranch']}",
             f"身命同宫:{head['mingBranch'] == head['shenBranch']}"]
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


def parse_line(line):
    """line: bytes。返回 (chart_row, palace_rows)。不解析 natal/daxian/liunian 文本。"""
    head = json.loads(line[:line.find(b',"natal"')] + b"}")
    flow = json.loads(line[line.rfind(b'"flow12":') + 9:].rstrip(b"\n")[:-1])
    assert len(flow) == 12, (head["k"], len(flow))
    palaces, palace_rows = [], []
    for f in flow:
        stars = []
        for kind in ("major", "lucky", "sha"):
            for s in f.get(kind, []):
                name, bright, sihua = parse_star(s)
                stars.append({"star": name, "kind": kind,
                              "brightness": bright, "sihua": sihua})
        pal = norm_palace(f["palace"])
        palaces.append({"branch": f["branch"], "palace": pal, "stars": stars})
        for x in stars:
            palace_rows.append([head["k"], pal, f["branch"], x["star"],
                                x["kind"], x["brightness"], x["sihua"]])
    dx = DX_RE.findall(line)
    ln = LN_RE.findall(line)
    assert len(dx) == 12, (head["k"], "daxian", len(dx))
    assert len(ln) == 120, (head["k"], "liunian", len(ln))
    daxian = json.dumps(
        [{"step": int(s), "age": [int(a), int(b)],
          "palace": norm_palace(p.decode())} for s, a, b, p in dx],
        ensure_ascii=False)
    liunian = json.dumps(
        [{"age": int(a), "palace": p.decode(), "taisuiPalace": tp.decode(),
          "taisuiSihua": json.loads(ts)} for a, p, tp, ts in ln],
        ensure_ascii=False)
    chart = [head["k"], head["jz"], head["jzName"], head["lm"], head["ld"],
             head["h"], head["g"], head["wxj"], head["mingBranch"],
             head["shenBranch"], head["ms"], features_of(head, palaces),
             daxian, liunian]
    return chart, palace_rows


CHART_COLS = ["k", "jz", "jz_name", "lm", "ld", "h", "g", "wxj", "ming_branch",
              "shen_branch", "ming_major", "features", "daxian", "liunian"]
PALACE_COLS = ["k", "palace", "branch", "star", "kind", "brightness", "sihua"]


def iter_lines(path):
    import shutil
    if shutil.which("zstd"):
        proc = subprocess.Popen(["zstd", "-dc", "--long=27", path],
                                stdout=subprocess.PIPE)
        yield from proc.stdout
        proc.wait()
        assert proc.returncode == 0, proc.returncode
    else:  # PC WSL 无 zstd CLI 时用 python zstandard 流式解压
        import zstandard
        with open(path, "rb") as f:
            reader = zstandard.ZstdDecompressor(max_window_size=1 << 27) \
                .stream_reader(f)
            buf = b""
            while True:
                chunk = reader.read(1 << 22)
                if not chunk:
                    break
                buf += chunk
                *lines, buf = buf.split(b"\n")
                for line in lines:
                    yield line + b"\n"
            if buf:
                yield buf


def extract_shard(path, jz):
    import pyarrow as pa
    import pyarrow.parquet as pq
    t0 = time.time()
    charts, palace_rows = [], []
    for line in iter_lines(path):
        if not line.strip():
            continue
        chart, rows = parse_line(line)
        charts.append(chart)
        palace_rows.extend(rows)
    assert len(charts) == 8640, len(charts)
    os.makedirs(os.path.join(HERE, "parts"), exist_ok=True)
    pq.write_table(
        pa.table({c: [r[i] for r in charts] for i, c in enumerate(CHART_COLS)}),
        os.path.join(HERE, "parts", f"charts-{jz:02d}.parquet"))
    pq.write_table(
        pa.table({c: [r[i] for r in palace_rows]
                  for i, c in enumerate(PALACE_COLS)}),
        os.path.join(HERE, "parts", f"palace_stars-{jz:02d}.parquet"))
    return {"jz": jz, "charts": len(charts), "palace_rows": len(palace_rows),
            "extract_s": round(time.time() - t0, 1)}


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def download_segmented(fname, raw, expect_bytes, segments):
    """分段并行下载（单连接限速时聚合带宽随连接数提升，实测见 REPORT.md）。"""
    from concurrent.futures import ThreadPoolExecutor
    seg_dir = raw + ".segs"
    os.makedirs(seg_dir, exist_ok=True)
    chunk = (expect_bytes + segments - 1) // segments
    ranges = [(i, i * chunk, min((i + 1) * chunk, expect_bytes) - 1)
              for i in range(segments)]

    def fetch(r):
        i, start, end = r
        seg = os.path.join(seg_dir, f"seg{i:03d}")
        want = end - start + 1
        if os.path.exists(seg) and os.path.getsize(seg) == want:
            return seg
        subprocess.run(
            ["curl", "-sfL", "--retry", "5", "--retry-delay", "10",
             "-r", f"{start}-{end}", "-o", seg, BASE_URL + fname],
            check=True)
        assert os.path.getsize(seg) == want, (seg, os.path.getsize(seg), want)
        return seg

    with ThreadPoolExecutor(max_workers=segments) as ex:
        segs = list(ex.map(fetch, ranges))
    with open(raw, "wb") as out:
        for seg in segs:
            with open(seg, "rb") as f:
                while True:
                    data = f.read(1 << 22)
                    if not data:
                        break
                    out.write(data)
    for seg in segs:
        os.remove(seg)
    os.rmdir(seg_dir)


def process_shard(spec, keep_raw=False, segments=1):
    jz, fname, expect_sha, expect_bytes = spec
    status_path = os.path.join(HERE, "status", f"{jz:02d}.json")
    part = os.path.join(HERE, "parts", f"charts-{jz:02d}.parquet")
    part2 = os.path.join(HERE, "parts", f"palace_stars-{jz:02d}.parquet")
    if (os.path.exists(status_path) and os.path.exists(part)
            and os.path.exists(part2)):
        return {"jz": jz, "skipped": True}
    os.makedirs(os.path.join(HERE, "raw_tmp"), exist_ok=True)
    os.makedirs(os.path.join(HERE, "status"), exist_ok=True)
    raw = os.path.join(HERE, "raw_tmp", fname)
    t0 = time.time()
    downloaded = False
    if not (os.path.exists(raw) and os.path.getsize(raw) == expect_bytes
            and sha256_of(raw) == expect_sha):
        # 复用 renhuai/raw 已有分片（如 14），避免重复下载
        reuse = os.path.join(HERE, "..", "renhuai", "raw", fname)
        if os.path.exists(reuse) and sha256_of(reuse) == expect_sha:
            raw = reuse
        else:
            if segments > 1:
                download_segmented(fname, raw, expect_bytes, segments)
            else:
                subprocess.run(
                    ["curl", "-fL", "--retry", "5", "--retry-delay", "10",
                     "-C", "-", "-o", raw, BASE_URL + fname],
                    check=True, stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL)
            downloaded = True
            got = sha256_of(raw)
            assert got == expect_sha, (fname, got, expect_sha)
            assert os.path.getsize(raw) == expect_bytes, fname
    dl_s = round(time.time() - t0, 1)
    result = extract_shard(raw, jz)
    result.update({"file": fname, "sha256_ok": True, "downloaded": downloaded,
                   "download_s": dl_s})
    with open(status_path, "w") as f:
        json.dump(result, f, ensure_ascii=False, indent=1)
    if downloaded and not keep_raw:
        os.remove(raw)
    print(json.dumps(result, ensure_ascii=False), flush=True)
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shards", help="如 0-14 或 0,1,2")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--segments", type=int, default=1,
                    help="每分片分段并行下载连接数")
    ap.add_argument("--keep-raw", action="store_true")
    ap.add_argument("--shard-file")
    ap.add_argument("--jz", type=int)
    args = ap.parse_args()
    if args.shard_file:
        print(extract_shard(args.shard_file, args.jz))
        return
    manifest = json.load(open(MANIFEST))
    specs = {s["jz"]: (s["jz"], s["file"], s["sha256"], s["zstBytes"])
             for s in manifest["shards"]}
    if "-" in args.shards:
        a, b = args.shards.split("-")
        wanted = list(range(int(a), int(b) + 1))
    else:
        wanted = [int(x) for x in args.shards.split(",")]
    jobs = [specs[j] for j in wanted]
    if args.workers == 1:
        for job in jobs:
            process_shard(job, args.keep_raw, args.segments)
    else:
        with ProcessPoolExecutor(max_workers=args.workers) as ex:
            futs = [ex.submit(process_shard, job, args.keep_raw, args.segments)
                    for job in jobs]
            for fut in as_completed(futs):
                print(fut.result(), flush=True)


if __name__ == "__main__":
    main()
