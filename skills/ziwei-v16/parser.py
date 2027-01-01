#!/usr/bin/env python3
"""V12 模块 A：文墨天机导出文本解析器。

容错原则（见 schema.md）：字段缺失标记不补造；同一文本内明示信息可互相
定位派生并记 provenance；未识别行保留在 extensions.unparsed_lines。
纯 Python 标准库。用法: python3 parser.py <命盘文本文件>  (输出 JSON)
"""
import json
import re
import sys

BRANCHES = "子丑寅卯辰巳午未申酉戌亥"
STEMS = "甲乙丙丁戊己庚辛壬癸"
PALACE_ORDER = ["命宫", "兄弟宫", "夫妻宫", "子女宫", "财帛宫", "疾厄宫",
                "迁移宫", "交友宫", "官禄宫", "田宅宫", "福德宫", "父母宫"]
PALACE_ALIASES = {"仆役宫": "交友宫", "奴仆宫": "交友宫",
                  "事业宫": "官禄宫", "相貌宫": "父母宫"}
MAJOR_STARS = {"紫微", "天机", "太阳", "武曲", "天同", "廉贞", "天府",
               "太阴", "贪狼", "巨门", "天相", "天梁", "七杀", "破军"}
BRIGHTNESS = "庙旺得利平不陷"
TRANSFORMS = "禄权科忌"
TRANSFORM_KEYS = {"禄": "lu", "权": "quan", "科": "ke", "忌": "ji"}

_NAME_ALT = "|".join(sorted(PALACE_ORDER + list(PALACE_ALIASES), key=len, reverse=True))
# 原生树形宫名带空格: 命 宫 / 兄 弟 宫 -> 字符间允许空白
_NAME_SPACED = "|".join(r"\s*".join(name) for name in
                        sorted(PALACE_ORDER + list(PALACE_ALIASES), key=len, reverse=True))
# 宫块头: 【命宫】丙寅 / 命 宫 [丙寅] [虚岁3-12] / 官 禄 宫 [庚午]（身宫）
_HEADER_RE = re.compile(
    r"^\s*[\[【]?\s*(" + _NAME_SPACED + r")\s*[\]】]?\s*[·:：]?\s*"
    r"(?:[\[【(（]\s*([" + STEMS + r"]?)([" + BRANCHES + r"])\s*[\]】)）]"
    r"|([" + STEMS + r"]?)([" + BRANCHES + r"]?))\s*"
    r"(.*)$")
_TREE_PREFIX = re.compile(r"^[\s├└│─━┃┏┗┠┨┬┴┼|]+")
_DECADE_RE = re.compile(r"(\d{1,3})\s*[-~～至]\s*(\d{1,3})")
_META_KEYS = {"基本信息", "阳历", "农历", "出生时间", "出生地", "命主", "身主",
              "子年斗君", "十二宫", "命盘信息", "四柱", "生肖", "星座"}
_STAR_TOKEN_SPLIT = re.compile(r"[、，,；;·\s]+")
# 无法识别的宫位标题(未知宫名): 须终止上一宫归属, 防跨宫污染
_UNKNOWN_TITLE_RE = re.compile(
    r"^[\[【]?\s*([\u4e00-\u9fff](?:\s*[\u4e00-\u9fff]){0,3}?\s*宫)"
    r"\s*[\]】]?\s*(?:[\[【(（].*|[:：].*|[" + STEMS + r"]?[" + BRANCHES + r"].*|)$")
_HEADER_TAGS = ("来因", "身宫")


FIELD_NAMES = {"主星", "辅星", "副星", "小星", "杂曜", "神煞", "星曜", "星",
               "大限", "流年", "小限", "自化", "四化", "生年四化"}

# 无键星曜行合法语法: 每 token 星名须在已知星曜词表内(主/辅/小星/神煞/长生博士诸神),
# 任意标签词(附注/说明等)不在词表, 整行不按星曜行处理, 防标签污染
MINOR_STARS = {"左辅", "右弼", "文昌", "文曲", "天魁", "天钺", "禄存", "天马",
               "擎羊", "陀罗", "火星", "铃星", "地空", "地劫"}
SMALL_STARS = {"天喜", "天姚", "红鸾", "天刑", "天巫", "天月", "阴煞", "台辅",
               "封诰", "天官", "天福", "天厨", "天才", "天寿", "龙池", "凤阁",
               "孤辰", "寡宿", "蜚廉", "破碎", "华盖", "咸池", "月德", "天德",
               "天虚", "天哭", "天使", "天伤", "截空", "旬空", "空亡", "副截",
               "副旬", "天贵", "恩光", "三台", "八座", "解神", "天解", "地解",
               "年解", "天哭", "天虚", "龙德", "白虎", "吊客", "丧门", "贯索",
               "官符", "小耗", "大耗", "岁建", "晦气", "病符", "博士", "力士",
               "青龙", "将军", "奏书", "飞廉", "喜神", "伏兵", "官府", "长生",
               "沐浴", "冠带", "临官", "帝旺", "衰", "病", "死", "墓", "绝",
               "胎", "养", "天伤", "天使"}
KNOWN_STARS = MAJOR_STARS | MINOR_STARS | SMALL_STARS
# 无关元数据: 导出工具的版本/符号说明/叠宫说明等, 不影响推演, 记录但不降级;
# 与真正影响推演的缺失/未知字段区分(后者仍入 unsupported 并降级)
_METADATA_KEYS = {"api版本", "版本", "软件版本", "排盘版本", "符号说明",
                  "限流叠宫", "叠宫说明", "生成时间", "导出时间", "排盘软件"}
_METADATA_SUBSTR = ("符号说明", "限流叠宫", "api版本")


def _is_metadata_key(key):
    if not key:
        return False
    k = key.lower()
    return k in _METADATA_KEYS or any(s in k for s in _METADATA_SUBSTR)


def _bare_star_line(line):
    """明确合法星曜语法: 整行仅由已知星曜 token 以分隔符连接组成。
    任一 token 星名不在词表(任意标签/字段名/附注) -> 不是无键星曜行。"""
    tokens = _split_star_tokens(line)
    if not tokens:
        return None
    stars = []
    for tok in tokens:
        star = parse_star_token(tok)
        if star is None or star["name"] not in KNOWN_STARS:
            return None
        stars.append(star)
    return stars


def _split_kv(line):
    """先识别行语法结构, 再判断字段是否受支持: 首个冒号前为键名候选,
    不限键名长度/空格数; 前缀本身是合法无键星曜行或含列表分隔符时不是键值行。"""
    m = re.match(r"^([^:：]+)[:：]\s*(.*)$", line)
    if not m:
        return None
    prefix = m.group(1).strip()
    if not prefix or re.search(r"[、，,；;]", prefix):
        return None
    if _bare_star_line(prefix) is not None:
        return None
    key = re.sub(r"[\s\[\]【】]", "", prefix)
    return key, m.group(2).strip()


def _empty_palace(name):
    return {"name": name, "branch": None, "stem": None, "present": False,
            "major_stars": [], "minor_stars": [], "small_stars": [],
            "self_transform": [], "decade_range": None, "annual_years": [],
            "annual_ages": [], "minor_limit_ages": [],
            "decade_transforms": {}, "annual_transforms": {},
            "tags": [], "source_lines": []}


def parse_star_token(token):
    """解析单个星曜标注，如 紫微(庙)[禄] / 武曲(旺)化科 / 左辅庙 / 禄存(庙)。
    自化标注与生年四化分离: 武曲(旺)[自化禄] / 武曲自化禄 / [离心自化忌]
    只进返回的 self_transform, 绝不写 transform(生年四化)。"""
    token = token.strip().strip("、，,；;·")
    # 方括号星曜标记: [紫微(庙)] / [廉贞(庙)[化禄]] 外层括号包裹整星
    while len(token) >= 2 and token[0] in "[【" and token[-1] in "]】":
        depth, wraps = 0, True
        for i, ch in enumerate(token):
            if ch in "[【(（":
                depth += 1
            elif ch in "]】)）":
                depth -= 1
                if depth == 0 and i < len(token) - 1:
                    wraps = False; break
        if not wraps or depth != 0:
            break
        token = token[1:-1].strip()
    if not token:
        return None
    brightness = None
    transform = None
    transform_src = None  # explicit=生年明示 / legacy=[禄]化禄简写
    self_transform = []
    unparsed = []
    conflicts = []

    def set_transform(ch, src):
        nonlocal transform, transform_src
        if transform is None:
            transform, transform_src = ch, src
        elif transform != ch:
            # 明确来源优先; 同级冲突不可裁决 -> 记录并降级(清空), 不先到先得
            if src == "explicit" and transform_src != "explicit":
                conflicts.append(f"生年四化简写化{transform}与明示化{ch}冲突, 取明示")
                transform, transform_src = ch, src
            elif transform_src == "explicit" and src != "explicit":
                conflicts.append(f"生年四化明示化{transform}与简写化{ch}冲突, 取明示")
            else:
                conflicts.append(f"生年四化冲突: 化{transform} vs 化{ch}, 降级不裁决")
                transform, transform_src = None, "conflict"

    def set_brightness(ch):
        nonlocal brightness
        if brightness is None:
            brightness = ch
        elif brightness != ch:
            conflicts.append(f"亮度冲突: {brightness} vs {ch}, 降级不裁决")
            brightness = None

    # 括号内标注严格分类: 亮度/生年四化/箭头自化/文字自化互不串扰
    for inner in re.findall(r"[\[【(（]([^\]】)）]*)[\]】)）]", token):
        inner_c = inner.strip()
        m = re.fullmatch(r"([↓↑])([" + TRANSFORMS + r"])", inner_c)
        if m:  # 箭头自化: ↓离心 ↑向心, 绝不产生生年四化
            self_transform.append({"transform": m.group(2),
                                   "direction": "离心" if m.group(1) == "↓" else "向心"})
            continue
        m = re.fullmatch(r"生年([" + TRANSFORMS + r"])", inner_c)
        if m:
            set_transform(m.group(1), "explicit"); continue
        if "自化" in inner_c:
            m = re.search(r"(离心|向心)?自化([" + TRANSFORMS + r"])", inner_c)
            if m:
                self_transform.append({"transform": m.group(2),
                                       "direction": m.group(1)})
            else:
                unparsed.append(inner_c)
            continue
        m = re.fullmatch(r"化([" + TRANSFORMS + r"])", inner_c)
        if m:
            set_transform(m.group(1), "legacy"); continue
        if re.fullmatch(r"[" + TRANSFORMS + r"]", inner_c):
            set_transform(inner_c, "legacy"); continue
        if re.fullmatch(r"[" + BRIGHTNESS + r"]", inner_c):
            set_brightness(inner_c); continue
        # 复合标注如 (庙旺) 不猜: 逐字仅取唯一亮度, 其余保留未识别
        bs = [c for c in inner_c if c in BRIGHTNESS]
        if len(bs) == 1 and len(inner_c) <= 2:
            set_brightness(bs[0])
        elif inner_c:
            unparsed.append(inner_c)
    name = re.sub(r"[\[【(（][^\]】)）]*[\]】)）]", "", token)
    # 自化后缀须先于化X后缀匹配, 否则 武曲自化禄 会误判生年化禄
    m = re.search(r"(离心|向心)?自化([" + TRANSFORMS + r"])$", name)
    if m:
        self_transform.append({"transform": m.group(2), "direction": m.group(1)})
        name = name[:m.start()]
    else:
        # 化X 后缀 (注意 禄存 的禄在名首, 不匹配 化禄 模式, 安全)
        m = re.search(r"化([" + TRANSFORMS + r"])$", name)
        if m:
            set_transform(m.group(1), "legacy")
            name = name[:m.start()]
    # 亮度后缀单字, 如 左辅庙; 星名至少保留 2 字
    if len(name) >= 3 and name[-1] in BRIGHTNESS and brightness is None:
        brightness = name[-1]
        name = name[:-1]
    name = name.strip()
    if (not name or name in FIELD_NAMES
            or not re.fullmatch(r"[\u4e00-\u9fff]{1,4}", name)):
        return None
    star = {"name": name, "brightness": brightness, "transform": transform}
    if conflicts:
        star["conflicts"] = conflicts
    if self_transform:
        star["self_transform"] = self_transform
    if unparsed:
        star["unparsed_annotations"] = unparsed
    return star


def _add_stars(palace, stars, bucket=None):
    """星曜入宫; 星曜标注里的自化分离进 palace.self_transform。"""
    for star in stars:
        for st in star.pop("self_transform", []):
            palace["self_transform"].append(
                {"star": star["name"], "transform": st["transform"],
                 "direction": st["direction"]})
        b = bucket or ("major_stars" if star["name"] in MAJOR_STARS else "minor_stars")
        palace[b].append(star)


def _split_star_tokens(text):
    """括号深度感知切分: [廉贞(庙)[化禄]] [天相(得)] 不被空格/括号拆散。"""
    tokens, buf, depth = [], [], 0
    for ch in text.strip():
        if ch in "[【(（":
            depth += 1
        elif ch in "]】)）":
            depth = max(0, depth - 1)
        if depth == 0 and ch in "、，,；;· \t":
            if buf:
                tokens.append("".join(buf)); buf = []
            continue
        buf.append(ch)
    if buf:
        tokens.append("".join(buf))
    return tokens


def parse_star_list(text):
    if text.strip() in ("无", "空宫", "无主星", "-", "无星"):
        return []
    text = re.sub(r"^\s*(主星|辅星|副星|小星|杂曜|神煞|星曜)\s*[:：]\s*", "", text)
    stars = []
    for tok in _split_star_tokens(text):
        star = parse_star_token(tok)
        if star:
            stars.append(star)
    return stars


def _parse_transform_line(text):
    """生年四化行: 廉贞化禄、破军化权… 或 禄:廉贞 权:破军…"""
    result = {}
    for star, tr in re.findall(r"([\u4e00-\u9fff]{2})化([" + TRANSFORMS + r"])", text):
        result[TRANSFORM_KEYS[tr]] = star
    if not result:
        for tr, star in re.findall(r"化?([" + TRANSFORMS + r"])\s*[:：\-—]\s*([\u4e00-\u9fff]{2})", text):
            result[TRANSFORM_KEYS[tr]] = star
    return result


def _parse_self_transform(text):
    """自化行: 武曲自化禄 / 离心自化禄(武曲) / 自化:武曲禄 …"""
    direction = None
    if "离心" in text:
        direction = "离心"
    elif "向心" in text:
        direction = "向心"
    out = []
    for star, tr in re.findall(r"([\u4e00-\u9fff]{2})自化([" + TRANSFORMS + r"])", text):
        out.append({"star": star, "transform": tr, "direction": direction})
    if not out:
        for tr, star in re.findall(r"自化([" + TRANSFORMS + r"])[(（]([\u4e00-\u9fff]{2})[)）]", text):
            out.append({"star": star, "transform": tr, "direction": direction})
    return out


def parse(text):
    chart = {
        "schema_version": "v12a-1",
        "source": "文墨天机文本",
        "gender": None,
        "five_element_bureau": None,
        "ming_gong": None,
        "shen_gong": None,
        "palaces": [_empty_palace(n) for n in PALACE_ORDER],
        "birth_transforms": {"lu": None, "quan": None, "ke": None, "ji": None},
        "completeness": {"missing": [], "degraded_conclusions": [],
                         "field_states": {}, "conflicts": [],
                         "parse_failed": [], "unsupported": []},
        "extensions": {"provenance": [], "unparsed_lines": [], "metadata": []},
    }
    by_name = {p["name"]: p for p in chart["palaces"]}
    prov = chart["extensions"]["provenance"]
    unparsed = chart["extensions"]["unparsed_lines"]
    shen_palace_name = None
    current = None
    metadata_mode = False
    parse_failed = chart["completeness"]["parse_failed"]
    unsupported = chart["completeness"]["unsupported"]

    lines = [ln.rstrip() for ln in text.splitlines()]
    for idx, raw in enumerate(lines):
        line = _TREE_PREFIX.sub("", raw.strip()).strip("-*#> ").strip()
        if not line or re.fullmatch(r"[-=_—~·\s]+", line):
            continue
        if "文墨天机" in line or "紫微斗数命盘" in line:
            continue

        # --- 宫块头判定 ---
        m = _HEADER_RE.match(line)
        if m:
            raw_name = re.sub(r"\s+", "", m.group(1))
            stem = m.group(2) or m.group(4) or ""
            branch = m.group(3) or m.group(5) or ""
            rest = m.group(6) or ""
            # 附加标签/干支/虚岁可任意组合: [来因][身宫] [丙寅] [虚岁3-12]
            tags, decade_m, unknown = [], None, []
            for inner in re.findall(r"[\[【(（]([^\]】)）]*)[\]】)）]", rest):
                inner_c = re.sub(r"\s+", "", inner)
                sb = re.fullmatch(r"([" + STEMS + r"]?)([" + BRANCHES + r"])", inner_c)
                if inner_c in _HEADER_TAGS:
                    tags.append(inner_c)
                elif sb and (sb.group(1) or not branch):
                    stem = stem or sb.group(1); branch = branch or sb.group(2)
                elif ("虚岁" in inner_c or "大限" in inner_c) and _DECADE_RE.search(inner_c):
                    decade_m = _DECADE_RE.search(inner_c)
                elif inner_c:
                    unknown.append(inner_c)
            bare = re.sub(r"[\[【(（][^\]】)）]*[\]】)）]", "", rest).strip(" ·:：")
            for tag in _HEADER_TAGS:
                if tag in bare:
                    tags.append(tag); bare = bare.replace(tag, "")
            if ("虚岁" in bare or "大限" in bare) and _DECADE_RE.search(bare):
                decade_m = decade_m or _DECADE_RE.search(bare)
                bare = _DECADE_RE.sub("", bare).replace("虚岁", "").replace("大限", "")
            bare = bare.strip(" ·:：岁")
            if bare:
                unknown.append(bare)
            body_mark = "身宫" in tags
            if unknown:
                # 已知宫名但标题含无法识别内容: 终止上一宫归属, 防跨宫污染
                current = None
                unparsed.append(raw.strip())
                continue
            name = PALACE_ALIASES.get(raw_name, raw_name)
            # 裸信息行「命宫：寅」: 无宫干、无括号, 且下一行不是星曜/大限行 -> 信息行
            bracketed = line[0] in "[【"
            nxt = next((l.strip() for l in lines[idx + 1:] if l.strip()), "")
            looks_like_block = bracketed or bool(stem) or bool(tags) or bool(decade_m) or \
                bool(re.match(r"(主星|辅星|副星|杂曜|星曜|大限|流年|自化)", nxt))
            if looks_like_block:
                if raw_name != name:
                    prov.append(f"宫名别名归一: {raw_name}->{name}")
                metadata_mode = False
                current = by_name[name]
                current["present"] = True
                current["source_lines"].append(idx + 1)
                if stem:
                    current["stem"] = stem
                if branch:
                    current["branch"] = branch
                for tag in tags:
                    if tag not in current["tags"]:
                        current["tags"].append(tag)
                if body_mark:
                    shen_palace_name = name
                if "来因" in tags:
                    prov.append(f"来因宫: {name}")
                if decade_m:
                    current["decade_range"] = [int(decade_m.group(1)),
                                               int(decade_m.group(2))]
                continue
            # 否则落入信息行解析
            current = None
        else:
            # 无法识别的新宫位标题: 立即终止上一宫数据归属
            um = _UNKNOWN_TITLE_RE.match(line)
            if um:
                uname = re.sub(r"\s+", "", um.group(1))
                if (_is_metadata_key(re.sub(r"[\s\[\]【】:：].*$", "", line))
                        or _is_metadata_key(re.sub(r"[\s\[\]【】:：]", "", line))):
                    pass  # 元数据行落入下方元数据处理, 不作未知宫位标题
                elif (uname not in PALACE_ORDER and uname not in PALACE_ALIASES
                        and uname not in ("身宫",)
                        and not uname.startswith(("流年", "大限", "小限"))
                        and not line.startswith("身宫在")):
                    current = None
                    unparsed.append(raw.strip())
                    unsupported.append(f"未知宫位标题: {raw.strip()}")
                    continue
        # --- 信息行 / 宫内行 ---
        body_at = re.match(r"^身宫在\s*(" + _NAME_ALT + r")", line)
        if body_at:
            shen_palace_name = PALACE_ALIASES.get(body_at.group(1), body_at.group(1))
            continue
        kv = _split_kv(line)
        key, value = kv if kv else (None, line)
        # 元数据段/行: 记录不降级; 段内行不参与解析, 防说明文字污染星曜
        if _is_metadata_key(key) or _is_metadata_key(re.sub(r"[\s\[\]【】:：]", "", line)):
            metadata_mode = True
            chart["extensions"]["metadata"].append(raw.strip())
            continue
        if metadata_mode:
            if key in _META_KEYS or key in FIELD_NAMES or key in (
                    "性别", "五行局", "五行局数", "命宫", "身宫", "宫干", "天干",
                    "地支", "大限虚岁", "虚岁", "大限范围", "小限虚岁", "流年虚岁",
                    "流年命宫") or (key and ("四化" in key or "自化" in key)) \
                    or _bare_star_line(line) is not None:
                metadata_mode = False
            else:
                chart["extensions"]["metadata"].append(raw.strip())
                continue
        if key in _META_KEYS or line in _META_KEYS:
            continue

        if key in ("性别",):
            g = re.search(r"[男女]", value)
            if g:
                chart["gender"] = g.group(0)
            continue
        if key in ("五行局", "五行局数"):
            b = re.search(r"[水木金土火][二三四五六]局", value)
            if b:
                chart["five_element_bureau"] = b.group(0)
            elif value:
                parse_failed.append(f"五行局原文存在但解析失败: {value}")
            continue
        if key in ("命宫",) and current is None:
            b = re.search(r"[" + BRANCHES + r"]", value)
            if b:
                chart["ming_gong"] = b.group(0)
            continue
        if key in ("身宫",) and current is None:
            pm = re.search(_NAME_ALT, value)
            b = re.search(r"[" + BRANCHES + r"]", value)
            if pm:
                shen_palace_name = PALACE_ALIASES.get(pm.group(0), pm.group(0))
            elif b:
                chart["shen_gong"] = b.group(0)
            continue
        if key and current is not None and "大限四化" in key:
            current["decade_transforms"].update(_parse_transform_line(value))
            continue
        if key and current is not None and "流年四化" in key:
            current["annual_transforms"].update(_parse_transform_line(value))
            continue
        if key and ("生年四化" in key or key == "四化"):
            chart["birth_transforms"].update(
                {k: v for k, v in _parse_transform_line(value).items() if v})
            continue

        if current is not None and key:
            if key in ("主星",):
                _add_stars(current, parse_star_list(value), "major_stars")
                continue
            if key in ("辅星", "副星"):
                _add_stars(current, parse_star_list(value), "minor_stars")
                continue
            if key in ("小星", "杂曜", "神煞"):
                _add_stars(current, parse_star_list(value), "small_stars")
                continue
            if key in ("星曜", "星"):
                _add_stars(current, parse_star_list(value))
                continue
            if "自化" in key:
                current["self_transform"].extend(_parse_self_transform(key + "：" + value))
                continue
            if key in ("大限", "大限虚岁", "虚岁", "大限范围"):
                r = _DECADE_RE.search(value)
                if r:
                    current["decade_range"] = [int(r.group(1)), int(r.group(2))]
                continue
            if key in ("小限", "小限虚岁"):
                current["minor_limit_ages"].extend(
                    int(a) for a in re.findall(r"\d{1,3}", value))
                continue
            if key in ("流年虚岁",):
                current["annual_ages"].extend(
                    int(a) for a in re.findall(r"\d{1,3}", value))
                continue
            if key in ("流年", "流年命宫"):
                years = [int(y) for y in re.findall(r"(?:19|20)\d{2}", value)]
                if years:
                    current["annual_years"].extend(years)
                elif "虚岁" in value:  # 流年虚岁序列与公历年份隔离
                    current["annual_ages"].extend(
                        int(a) for a in re.findall(r"\d{1,3}", value))
                continue
            if key in ("宫干", "天干"):
                s = re.search(r"[" + STEMS + r"]", value)
                if s:
                    current["stem"] = s.group(0)
                continue
            if key in ("地支",):
                b = re.search(r"[" + BRANCHES + r"]", value)
                if b:
                    current["branch"] = b.group(0)
                continue
        # 未知键值行(有键名+冒号但键未识别): 入 unsupported/unparsed 并降级,
        # 绝不落入无键星曜容错, 防未知字段里的星曜/四化污染本宫与下游
        if key:
            unsupported.append(f"未知字段: {raw.strip()}")
            unparsed.append(raw.strip())
            continue
        # 方括号标签行: [任意标签] 紫微[旺] (无冒号) 隔离, 不靠关键词黑名单;
        # 合法无键星曜行整行符合星曜语法(见 _bare_star_line), 标签行不符合
        if line[0] in "[【" and _bare_star_line(line) is None:
            unsupported.append(f"未知字段: {raw.strip()}")
            unparsed.append(raw.strip())
            continue
        # 宫内无键星曜行: 形如「紫微(庙)、天府(得)」, 整行须符合合法星曜语法
        if current is not None:
            bare_stars = _bare_star_line(line)
            if bare_stars:
                _add_stars(current, bare_stars)
                continue
        if current is not None and any(n in line for n in KNOWN_STARS):
            unsupported.append(f"未知字段: {raw.strip()}")
        unparsed.append(raw.strip())

    _derive(chart, by_name, shen_palace_name)
    _completeness(chart)
    return chart


def _derive(chart, by_name, shen_palace_name):
    """同文本明示信息互相定位; 每项派生记 provenance。"""
    prov = chart["extensions"]["provenance"]
    bt = chart["birth_transforms"]
    # 星曜标注 -> 生年四化 / 生年四化 -> 星曜标注
    conflicts = chart["completeness"]["conflicts"]
    for palace in chart["palaces"]:
        for star in (palace["major_stars"] + palace["minor_stars"]
                     + palace.get("small_stars", [])):
            for c in star.get("conflicts", []):
                conflicts.append(f"{palace['name']}{star['name']}: {c}")
            if star["transform"]:
                k = TRANSFORM_KEYS[star["transform"]]
                if bt[k] is None:
                    bt[k] = star["name"]
                    prov.append(f"birth_transforms.{k} 由{palace['name']}星曜标注派生: {star['name']}")
                elif bt[k] != star["name"]:
                    conflicts.append(
                        f"生年化{star['transform']}冲突: 四化行={bt[k]} vs "
                        f"{palace['name']}标注={star['name']}, 保留四化行明示并标记冲突")
    for palace in chart["palaces"]:
        for star in (palace["major_stars"] + palace["minor_stars"]
                     + palace.get("small_stars", [])):
            for tr, k in TRANSFORM_KEYS.items():
                if bt[k] == star["name"] and star["transform"] is None:
                    star["transform"] = tr
                    prov.append(f"{palace['name']}{star['name']}四化标注由生年四化行派生: 化{tr}")
    if chart["ming_gong"] is None and by_name["命宫"]["branch"]:
        chart["ming_gong"] = by_name["命宫"]["branch"]
        prov.append("ming_gong 由命宫宫块地支派生")
    if chart["shen_gong"] is None and shen_palace_name:
        branch = by_name[shen_palace_name]["branch"]
        if branch:
            chart["shen_gong"] = branch
            prov.append(f"shen_gong 由身宫所在{shen_palace_name}地支派生")


def _completeness(chart):
    missing, degraded = [], []
    for field, label in [("gender", "性别"), ("five_element_bureau", "五行局"),
                         ("ming_gong", "命宫地支"), ("shen_gong", "身宫地支")]:
        if chart[field] is None:
            missing.append(field)
            degraded.append(f"{label}缺失, 相关基础结论降级")
    for k, label in [("lu", "化禄"), ("quan", "化权"), ("ke", "化科"), ("ji", "化忌")]:
        if chart["birth_transforms"][k] is None:
            missing.append(f"birth_transforms.{k}")
            degraded.append(f"生年{label}缺失, {label}落宫不可计算")
    for palace in chart["palaces"]:
        name = palace["name"]
        if not palace["present"]:
            missing.append(f"palaces.{name}")
            degraded.append(f"{name}整宫缺失, 该宫一切结构结论不可计算")
            continue
        if palace["branch"] is None:
            missing.append(f"palaces.{name}.branch")
            degraded.append(f"{name}地支缺失, 三方四正/对宫关系不完整")
        if palace["stem"] is None:
            missing.append(f"palaces.{name}.stem")
            degraded.append(f"{name}宫干缺失, 该宫宫干四化与自化推算不可计算")
        if palace["decade_range"] is None:
            missing.append(f"palaces.{name}.decade_range")
            degraded.append(f"{name}大限缺失, 大限定位可能不完整")
    comp = chart["completeness"]
    comp["missing"] = missing
    comp["degraded_conclusions"] = degraded + [
        f"解析冲突需下游降级: {c}" for c in comp["conflicts"]] + [
        f"未支持内容已隔离不参与计算: {u}" for u in comp["unsupported"]]
    states = {}
    for field in ("gender", "five_element_bureau", "ming_gong", "shen_gong"):
        if chart[field] is not None:
            states[field] = "recognized"
        elif any(field in pf or (field == "five_element_bureau" and "五行局" in pf)
                 for pf in comp["parse_failed"]):
            states[field] = "parse_failed"
        else:
            states[field] = "missing"
    for k in ("lu", "quan", "ke", "ji"):
        states[f"birth_transforms.{k}"] = (
            "recognized" if chart["birth_transforms"][k] else "missing")
    for palace in chart["palaces"]:
        name = palace["name"]
        if not palace["present"]:
            states[f"palaces.{name}"] = "missing"
        elif not palace["major_stars"]:
            states[f"palaces.{name}"] = "empty"  # 明确为空宫(无主星)
        else:
            states[f"palaces.{name}"] = "recognized"
    if comp["conflicts"]:
        states["_conflicts"] = "conflict"
    if comp["unsupported"]:
        states["_unsupported"] = "unsupported"
    comp["field_states"] = states


def main(argv):
    if len(argv) != 2:
        print("用法: python3 parser.py <命盘文本文件>", file=sys.stderr)
        return 2
    with open(argv[1], encoding="utf-8") as fh:
        chart = parse(fh.read())
    print(json.dumps(chart, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
