"""X2 格局规则引擎原型：成立/破格/加分三层，可执行、可追溯。

接口（INTERFACE.md）：evaluate(feat) -> [{pattern, desc, ...}]
feat 为 features.chart_features 输出：star_palace/palace_stars/transforms，
可选 brightness {星: 庙旺利平不陷}、palace_branch {宫: 地支}；缺失时相关
条件降级标注 unknown，不补造。规则为传统通例启发式（格局名与三层结构
借鉴 x-iztro 64 格局 / zhenyi-ziwei analysis.js，均 MIT），未经预测
有效性验证；与文墨/V16 口径差异登记不覆盖，KD-1 见 AUDIT.md。
"""
PALACES = ["命宫", "兄弟宫", "夫妻宫", "子女宫", "财帛宫", "疾厄宫",
           "迁移宫", "交友宫", "官禄宫", "田宅宫", "福德宫", "父母宫"]
IDX = {p: i for i, p in enumerate(PALACES)}
SANFANG = ["命宫", "财帛宫", "官禄宫", "迁移宫"]  # 命宫三方四正
SHA = ["擎羊", "陀罗", "火星", "铃星", "地空", "地劫"]
BRIGHT_OK = {"庙", "旺", "得", "利"}


class Ctx:
    def __init__(self, feat):
        self.sp = feat.get("star_palace") or {}
        self.ps = feat.get("palace_stars") or {}
        self.tr = feat.get("transforms") or {}
        self.br = feat.get("brightness") or {}
        self.pb = feat.get("palace_branch") or {}

    def pal(self, star):
        return self.sp.get(star)

    def in_pals(self, star, pals):
        return self.sp.get(star) in pals

    def same(self, a, b):
        return self.sp.get(a) is not None and self.sp.get(a) == self.sp.get(b)

    def sanfang(self, star):
        return self.in_pals(star, SANFANG)

    def neighbors(self, pal):
        i = IDX[pal]
        return [PALACES[(i - 1) % 12], PALACES[(i + 1) % 12]]

    def jia(self, a, b, pal="命宫"):
        """a、b 分居 pal 两邻宫（夹）。"""
        n = self.neighbors(pal)
        return {self.sp.get(a), self.sp.get(b)} == set(n)

    def sha_in_sanfang(self):
        return [s for s in SHA if self.sanfang(s)]

    def ji_in_sanfang(self):
        return [s for s, t in self.tr.items() if t == "忌" and self.sanfang(s)]

    def bright(self, star):
        """True 庙旺利得 / False 平不陷 / None 未知（降级不猜）。"""
        b = self.br.get(star)
        if b is None:
            return None
        return b in BRIGHT_OK


def _hit(name, desc, palace, stars, bonus, breaking, variant=None):
    return {"pattern": name, "desc": desc, "palace": palace, "stars": stars,
            "bonus": bonus, "breaking": breaking, "broken": bool(breaking),
            "variant": variant, "source": "x2-rules-v1"}


def _common_breaking(c):
    b = []
    sha = c.sha_in_sanfang()
    if sha:
        b.append("三方四正会煞：" + "、".join(sha))
    ji = c.ji_in_sanfang()
    if ji:
        b.append("三方四正会化忌：" + "、".join(ji))
    return b


def _bonus(c):
    b = []
    for s in ("左辅", "右弼", "文昌", "文曲", "天魁", "天钺"):
        if c.sanfang(s):
            b.append(s + "会照")
    for s, t in c.tr.items():
        if t in "禄权科" and c.sanfang(s):
            b.append(f"{s}化{t}会照")
    return b


# 每条规则：(名称, 说明, 判定函数 ctx->hit|None)
def _r_zi_fu(c):
    if c.same("紫微", "天府"):
        p = c.pal("紫微")
        return _hit("紫府同宫", "紫微天府同宫", p, ["紫微", "天府"],
                    _bonus(c), _common_breaking(c))


def _r_jun_chen(c):
    if c.in_pals("紫微", ["命宫"]) and c.sanfang("左辅") and c.sanfang("右弼"):
        return _hit("君臣庆会", "紫微坐命辅弼同会三方四正", "命宫",
                    ["紫微", "左辅", "右弼"], _bonus(c), _common_breaking(c))


def _r_fu_xiang(c):
    if c.sanfang("天府") and c.sanfang("天相") and not c.same("天府", "天相"):
        return _hit("府相朝垣", "天府天相分守三方朝命", "命宫",
                    ["天府", "天相"], _bonus(c), _common_breaking(c))


def _r_sha_po_lang(c):
    if all(c.sanfang(s) for s in ("七杀", "破军", "贪狼")):
        return _hit("杀破狼", "杀破狼齐入命宫三方四正", "命宫",
                    ["七杀", "破军", "贪狼"], _bonus(c), _common_breaking(c))


def _r_ji_yue(c):
    stars = ["天机", "太阴", "天同", "天梁"]
    if all(c.sanfang(s) for s in stars):
        return _hit("机月同梁", "机月同梁齐入三方四正", "命宫", stars,
                    _bonus(c), _common_breaking(c), variant="surround")


def _r_huo_tan(c):
    for sha, name in (("火星", "火贪格"), ("铃星", "铃贪格")):
        if c.sanfang("贪狼") and (c.same("贪狼", sha) or c.sanfang(sha)):
            br = ["贪狼化忌"] if c.tr.get("贪狼") == "忌" else []
            return _hit(name, f"贪狼会{sha}入三方", c.pal("贪狼"),
                        ["贪狼", sha], _bonus(c), br,
                        variant="same" if c.same("贪狼", sha) else "surround")


def _r_wu_tan(c):
    if c.sanfang("武曲") and c.sanfang("贪狼"):
        return _hit("武贪格", "武曲贪狼会入三方", "命宫", ["武曲", "贪狼"],
                    _bonus(c), _common_breaking(c))


def _r_ri_yue_bing_ming(c):
    if c.sanfang("太阳") and c.sanfang("太阴"):
        br, unk = _common_breaking(c), []
        for s in ("太阳", "太阴"):
            v = c.bright(s)
            if v is False:
                br.append(f"{s}落陷（亮度{c.br[s]}）")
            elif v is None:
                unk.append(s + "亮度未知")
        return _hit("日月并明", "日月会照三方四正", "命宫", ["太阳", "太阴"],
                    _bonus(c), br, variant=";".join(unk) or None)


def _r_ri_yue_fan_bei(c):
    if c.sanfang("太阳") and c.sanfang("太阴"):
        dim = [s for s in ("太阳", "太阴") if c.bright(s) is False]
        if len(dim) == 2:
            return _hit("日月反背", "日月俱落陷会照", "命宫",
                        ["太阳", "太阴"], [], ["日月落陷"])


def _r_ri_zhao(c):
    if c.same("太阳", "天梁") and c.in_pals("太阳", ["命宫", "迁移宫"]):
        return _hit("日照雷门", "太阳天梁同宫居命迁", c.pal("太阳"),
                    ["太阳", "天梁"], _bonus(c), _common_breaking(c))


def _r_yue_lang(c):
    if c.same("太阴", "天机") and c.in_pals("太阴", ["命宫", "迁移宫"]):
        return _hit("月朗天门", "太阴天机同宫居命迁", c.pal("太阴"),
                    ["太阴", "天机"], _bonus(c), _common_breaking(c))


def _r_ju_ri(c):
    if c.same("巨门", "太阳"):
        br = ["巨门化忌"] if c.tr.get("巨门") == "忌" else []
        return _hit("巨日同宫", "巨门太阳同宫", c.pal("巨门"),
                    ["巨门", "太阳"], _bonus(c), br)


def _r_shi_zhong(c):
    if c.same("巨门", "天机") and c.in_pals("巨门", ["命宫"]):
        return _hit("石中隐玉", "巨门天机同宫守命", "命宫",
                    ["巨门", "天机"], _bonus(c), _common_breaking(c))


def _r_qi_sha_chao_dou(c):
    if c.in_pals("七杀", ["命宫", "迁移宫"]):
        br = []
        if c.bright("七杀") is False:
            br.append("七杀落陷")
        return _hit("七杀朝斗", "七杀居命迁朝斗", c.pal("七杀"), ["七杀"],
                    _bonus(c), br + _common_breaking(c))


def _r_ying_xing(c):
    if c.in_pals("破军", ["命宫"]) and c.pb.get("命宫") in ("子", "午"):
        return _hit("英星入庙", "破军坐命子午宫", "命宫", ["破军"],
                    _bonus(c), _common_breaking(c))


def _r_yang_liang(c):
    if all(c.sanfang(s) for s in ("太阳", "天梁", "文昌")) and (
            c.sanfang("禄存") or any(t == "禄" and c.sanfang(s)
                                     for s, t in c.tr.items())):
        return _hit("阳梁昌禄", "阳梁昌禄齐会三方", "命宫",
                    ["太阳", "天梁", "文昌"], _bonus(c), _common_breaking(c))


def _r_san_qi(c):
    got = {t for s, t in c.tr.items() if t in "禄权科" and c.sanfang(s)}
    if len(got) == 3:
        return _hit("三奇加会", "禄权科三吉化齐会三方", "命宫",
                    [s for s, t in c.tr.items() if t in "禄权科"],
                    _bonus(c), _common_breaking(c))


def _r_lu_ma(c):
    if c.same("禄存", "天马") or (c.sanfang("禄存") and c.sanfang("天马")):
        p = c.pal("禄存")
        return _hit("禄马交驰", "禄存天马同宫或会照三方", p,
                    ["禄存", "天马"], _bonus(c), [],
                    variant="same" if c.same("禄存", "天马") else "surround")


def _r_ma_tou(c):
    if c.same("擎羊", "天马") and c.pb.get(c.pal("擎羊")) == "午":
        return _hit("马头带箭", "擎羊天马同宫居午", c.pal("擎羊"),
                    ["擎羊", "天马"], [], [])


def _jia_rule(name, a, b, desc):
    def f(c):
        if c.jia(a, b):
            return _hit(name, desc, "命宫", [a, b], _bonus(c),
                        _common_breaking(c))
    return f


def _r_xing_qiu(c):
    if c.same("廉贞", "天相") and c.sanfang("擎羊"):
        return _hit("刑囚夹印", "廉贞天相同宫会擎羊", c.pal("廉贞"),
                    ["廉贞", "天相", "擎羊"], [],
                    ["廉贞化忌"] if c.tr.get("廉贞") == "忌" else [])


def _r_ling_chang(c):
    if all(c.sanfang(s) for s in ("铃星", "文昌", "陀罗", "武曲")):
        return _hit("铃昌陀武", "铃昌陀武齐会三方", "命宫",
                    ["铃星", "文昌", "陀罗", "武曲"], [], ["四星会照"])


def _r_ming_wu(c):
    if not c.ps.get("命宫"):
        return _hit("命无正曜", "命宫无主星借对宫", "命宫", [],
                    _bonus(c), _common_breaking(c))


def _r_lu_feng_chong_po(c):
    if c.sanfang("禄存") and (c.same("禄存", "地空") or c.same("禄存", "地劫")):
        return _hit("禄逢冲破", "禄存同宫空劫", c.pal("禄存"),
                    ["禄存"], [], ["空劫同宫破禄"])


RULES = [
    ("紫府同宫", _r_zi_fu), ("君臣庆会", _r_jun_chen),
    ("府相朝垣", _r_fu_xiang), ("杀破狼", _r_sha_po_lang),
    ("机月同梁", _r_ji_yue), ("火贪/铃贪", _r_huo_tan),
    ("武贪格", _r_wu_tan), ("日月并明", _r_ri_yue_bing_ming),
    ("日月反背", _r_ri_yue_fan_bei), ("日照雷门", _r_ri_zhao),
    ("月朗天门", _r_yue_lang), ("巨日同宫", _r_ju_ri),
    ("石中隐玉", _r_shi_zhong), ("七杀朝斗", _r_qi_sha_chao_dou),
    ("英星入庙", _r_ying_xing), ("阳梁昌禄", _r_yang_liang),
    ("三奇加会", _r_san_qi), ("禄马交驰", _r_lu_ma),
    ("马头带箭", _r_ma_tou),
    ("左右夹命", _jia_rule("左右夹命", "左辅", "右弼", "辅弼夹命宫")),
    ("昌曲夹命", _jia_rule("昌曲夹命", "文昌", "文曲", "昌曲夹命宫")),
    ("魁钺夹命", _jia_rule("魁钺夹命", "天魁", "天钺", "魁钺夹命宫")),
    ("羊陀夹命", _jia_rule("羊陀夹命", "擎羊", "陀罗", "羊陀夹命宫")),
    ("火铃夹命", _jia_rule("火铃夹命", "火星", "铃星", "火铃夹命宫")),
    ("空劫夹命", _jia_rule("空劫夹命", "地空", "地劫", "空劫夹命宫")),
    ("刑囚夹印", _r_xing_qiu), ("铃昌陀武", _r_ling_chang),
    ("命无正曜", _r_ming_wu), ("禄逢冲破", _r_lu_feng_chong_po),
]


def evaluate(feat):
    """返回命中格局列表；单条规则异常记录 error 不中断（不静默吞）。"""
    c = Ctx(feat or {})
    hits = []
    for name, fn in RULES:
        try:
            h = fn(c)
        except Exception as e:  # 规则缺陷须可见
            hits.append({"pattern": name, "desc": "", "error": repr(e)})
            continue
        if h:
            hits.append(h)
    return hits
