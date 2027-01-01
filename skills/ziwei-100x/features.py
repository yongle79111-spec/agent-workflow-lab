"""100X 特征层：V16 解析结果 -> 可计算特征向量（C级结构枚举亦用同一表示）。"""
PALACES = ["命宫","兄弟宫","夫妻宫","子女宫","财帛宫","疾厄宫","迁移宫","交友宫","官禄宫","田宅宫","福德宫","父母宫"]
MAIN_STARS = ["紫微","天机","太阳","武曲","天同","廉贞","天府","太阴","贪狼","巨门","天相","天梁","七杀","破军"]

def chart_features(chart):
    star_palace, palace_stars, transforms = {}, {}, {}
    palaces = chart.get("palaces") or []
    if isinstance(palaces, dict):
        palaces = [{"name": k, **(v or {})} for k, v in palaces.items()]
    for p in palaces:
        name = p.get("name")
        if name not in PALACES:
            continue
        majors = p.get("major_stars") or p.get("main_stars") or []
        minors = p.get("minor_stars") or p.get("aux_stars") or []
        palace_stars[name] = [s.get("name") for s in majors if s.get("name")]
        for s in majors + minors:
            if s.get("name"):
                star_palace[s["name"]] = name
            if s.get("transform"):
                transforms[s["name"]] = s["transform"]
    missing = [p for p in PALACES if p not in palace_stars]
    return {"star_palace": star_palace, "palace_stars": palace_stars,
            "missing_palaces": missing, "transforms": transforms, "wuxingju": chart.get("five_element_bureau") or chart.get("wuxingju")}

def feature_keys(feat):
    keys = set()
    for star, pal in feat["star_palace"].items():
        if star in MAIN_STARS:
            keys.add(f"{star}@{pal}")
    for star, t in feat["transforms"].items():
        keys.add(f"{star}化{t}")
    for pal, stars in feat["palace_stars"].items():
        if len(stars) >= 2:
            keys.add(f"{'+'.join(sorted(stars))}@{pal}")
        if not stars:
            keys.add(f"空宫@{pal}")
    return keys
