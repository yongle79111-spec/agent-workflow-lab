# 紫微 V5.1 Round4-A：结构化推演账本 + 反事实消融设计与小批量试跑

> 边界：合成案例、合成规则与权重；传统文化解释 / AI 推断，不构成医疗、投资、法律意见，不验证预测效力。SSH 阻塞，真实 v3.3 不可达，**未实跑、不虚构**。依据：`round3/backend-gap.md`、`round2/cases2.md`、`round2/outputs.md`、`expression-layer-v5exp.md` §1.1。预注册文件：`ablation-prereg.md`，冻结正文 sha256 `36333731ca51c591456f702c5da583016e32acfcb1290dd00202397d60779548`；git 提交 `0c0b31750550de5b57e8025829a12697cc5b2256`，提交时间 2026-12-30T07:35:07+00:00（15:35:07 Asia/Shanghai）。**如实限定**：该提交是整改时对原样预注册正文的补提交，提交时间晚于消融试跑落盘，只能核验“预注册正文自 ledger 记录哈希以来未改”，不能独立证明预注册先于结论生成；先于生成的证据仅有文件 mtime（2026-12-30 07:31:48 UTC）早于本文件原稿 mtime（07:32:57 UTC）这一弱证据。下一轮须在生成前提交预注册并记录提交哈希（§3.4）。

核心判断：账本的价值不是把命理“量化成真”，而是让每条 claim **可追溯、可裁决、可过期、可弃权、可消融**。权重是审计工具（暴露谁在支撑结论），不是概率；净分高只表示“在本套自拟规则内证据收敛”，不表示事件更可能发生。

---

## 1. 账本 Schema

### 1.1 Claim 字段（必填，缺项降级/弃权）

| 字段 | 内容与约束 |
|---|---|
| `claim_id / topic / statement` | 一条 claim 只说一个方向；复合结论（如例11）必须拆条，不得整段冻结 |
| `layer` | `本命 / 大限 / 流年` 三选一主层 + `window{start,end,expiry}`；无窗口的大限/流年 claim 不得表达为时段判断；过期 claim 自动 `status: expired`，前台禁用 |
| `conditions` | 适用条件（时辰准确、岗位类型等）+ `exceptions`（出现什么则不成立）+ `forbidden_extrapolation` |
| `evidence[]` | 每条：`rule_id`、宫位、星曜/四化、庙旺（未知写 `unknown`，不得补）、`palace_role`（primary/secondary/tertiary/irrelevant）、`direction`（support/oppose）、`weight` 及计算式、`bridge` 标注 |
| `bridge` | `none`（规则直出）/ `sourced`（给出处）/ `author_inference`（作者推断）；后者权重封顶且**不得单独支撑 claim**（针对 backend-gap §3 桥接无出处） |
| `conflict` | 正/负证据和、冲突指数、所用裁决规则编号、裁决结果 |
| `score / strength / abstain / frontend_status` | 净分 S、强度映射、是否弃权及原因；`frontend_status` 只能是 `publishable` 或 `abstain_notice_only`（§1.4.3）；弃权是合法输出，不是失败 |
| `trace` | 追溯链：命盘格 → rule_id → evidence_id → claim_id → 前台句 id；任一环缺失标 `trace_broken: true` 并**强制弃权**（无论 S 多高）：statement 隔离在账本内，禁止以任何措辞作为推演结论输出，前台只出统一弃权句 + 与结论分离的待核实提示（§1.4.3） |
| `unused_signals` | 本例已列但未取用的四化/辅星及不用理由（针对 §2 选择性取用）；理由只能是“与本 claim 主题无关（预声明）/ 权重为零规则”，不得事后挑 |

### 1.2 规则条目（单星词典的替代物）

规则不是“巨门＝口舌”，而是带条件的四元组，缺条件不得入账：

```yaml
rule_id: R-GUANLU-TIANJI-JUMEN-01
pattern: {palace: 官禄, stars: [天机, 巨门], sihua: null, brightness: unknown}
condition: 同宫且有文昌/文曲同宫或三合时，取“分析—表达—成文”义；无文星时降为弱信号
effect: 支持“靠专业判断与标准立身”类 claim；不支持人事动员类 claim
reliability: 1.0        # 带条件组合=1.0；四化落宫=0.9；带条件单星=0.7；桥接=0.4；裸词典=0（禁用）
source: author_synthesis  # sourced 须填出处；author_synthesis 须明示为本项目自拟、未验证
counterexample: 若同宫见火星/铃星且化忌，本规则停用，转冲突裁决
```

同一颗星在不同例中方向翻转（如巨门 10 例吉凶不一）时，必须由 `condition` 的差异解释；解释不了的翻转记为规则缺陷，不得靠语境圆场。

### 1.3 权重与净分（审计用，非概率）

```
contribution_raw = direction(±1) × palace_role(primary 1.0 / secondary 0.6 / tertiary 0.3 / irrelevant 0)
             × reliability(见上) × evidence_strength(strong 1.0 / moderate 0.6 / weak 0.3)，单条封顶 |0.8|
contribution_counted = contribution_raw 四舍五入到 2 位小数后，经 §1.4 管线压制/去重/tertiary 守卫后的入账值（被压制项记 0 并留痕）
net = Σcontribution_counted；S = clamp(0.8 × net, -2, +2)，显示 2 位小数，阈值判定用显示值
强度区间（端点写死）：强 |S|∈[1.2, 2]；中 |S|∈[0.8, 1.2)；弱 |S|∈[0.4, 0.8)；|S|<0.4 弃权。即 S=0.40 为弱（可发布，仍须过其它弃权触发项），S=0.39 弃权；S=0.80 为中，S=1.20 为强
冲突指数 = min(正和,|负和|) / max(正和,|负和|)，正/负和只计 contribution_counted；一侧为 0、另一侧 >0 时指数=0；两侧均为 0（无入账证据）时指数定义为 0 并标 `no_counted_evidence: true`，同时按无 primary/secondary 直出证据弃权，不作 0/0
冲突触发：指数 >0.6（严格大于，=0.6 不触发）且 |S|<0.8 → 直接弃权。无“降一级”自由裁量：强度档只由 |S| 区间决定，冲突只决定弃权与否
```

四条防伪量化纪律：①权重与规则同为自拟，S 只能横向比较“哪条 claim 证据更收敛”，不得换算概率、不得对客户报数字；②同一宫位同一组星在多条 claim 中重复计数须标注 `shared_evidence`，防一份证据撑起整篇（同 claim 内去重见 §1.4.2）；③**缺席 ≠ 反证**：某信号被消融/不存在时记 0，只有规则明示预测相反行为时才记负分（§3 A2 由此得出不敏感结果）；④**S 为负的语义**：只表示原 statement 受到反证/不被现有信号支持。前台（未弃权时）只能说“现有信号不支持〔statement〕”，**不得自动生成相反 claim**（如把“适合专业型管理”翻成“适合纯行政管理”）——相反方向若要主张，须另立 claim、独立取证计分，因为原命题的否定不等于某个具体反命题成立。

### 1.4 冲突裁决：计分管线（顺序即优先级，逐步执行、逐步留痕）

裁决不是计分后的解释，而是计分过程本身。固定管线，任何一步的排除/压制都保留原行并写 `counted: 0, suppressed_by: <步骤编号>`：

| 步骤 | 操作 | 规则 |
|---|---|---|
| 0 资格筛选 | 剔除不入账证据 | layer 与 claim 主层不符者只作背景（本命证据不得推翻大限/流年时段 claim，治三层塌缩）；窗口过期/未知却作时段断言、conditions 不满足、counterexample 触发、`palace_role: irrelevant`、裸词典（reliability=0）→ counted=0。`trace_broken` 不在此剔除证据，而是整条 claim 强制弃权（步骤 6） |
| 1 规则压制 | 同宫冲突定胜负 | 同宫同层内四化落宫证据与单星释义方向冲突 → 单星项压制（四化 > 单星）；`author_inference` 桥接与规则直出方向冲突 → 桥接压制；对宫冲照按 secondary 计，空宫借对宫写 `borrowed_from` 且 reliability 降一档，借用与对宫独立证据不得同计（同源，步骤 2 处理） |
| 2 同源去重 | 防重复计权（§1.4.2） | 同一 `source_group` 内只计最高优先级一档，其余 counted=0 |
| 3 计分 | 算 contribution_counted | 按 §1.3 公式与封顶；分开小计 primary+secondary 合计 `PS` 与 tertiary 合计 `T` |
| 4 tertiary 方向守卫 | tertiary 不得翻 primary 方向 | `PS≠0` 时，`T` 的反向部分封顶为 `|PS|`：`PS>0` 时 `T_counted=max(T, -PS)`，`PS<0` 时 `T_counted=min(T, -PS)`，超出部分记 suppressed。于是 tertiary 只能把 net 推向 0（触发弃权）、不能推过 0 翻方向；翻方向必须来自 primary/secondary 反证本身。`PS=0`（无 primary/secondary 入账证据）→ 直接弃权，tertiary/桥接不得单独定方向 |
| 5 冲突与强度 | 算指数、定档 | 冲突指数按 §1.3（只计 counted，含守卫后 tertiary）；强度档只由 \|S\| 区间决定 |
| 6 弃权与前台门控 | 定 frontend_status | 任一触发即弃权：\|S\|<0.4；冲突指数 >0.6 且 \|S\|<0.8；PS=0；只剩桥接支撑；主层窗口过期/未知却作时段断言；trace 断裂。弃权后行为统一见 §1.4.3 |

#### 1.4.1 可复算冲突实例（合成 claim CX-01，验证管线唯一决定结果）

statement（合成）：「本大限适合带同专业小团队」，layer=大限、窗口已给、trace 完整。

| evidence | 内容 | raw | 管线处理 | counted |
|---|---|---|---|---|
| E-CX-1 | 官禄组合 primary support strong | 1.0×1.0×1.0 封顶 +0.80 | 步骤 2 同源组 G1 最高档，入账 | +0.80 |
| E-CX-2 | 同宫单星（组合子集）primary support strong | 1.0×0.7×1.0=+0.70 | 步骤 2 同源 G1 被组合覆盖，压制 | 0 |
| E-CX-3 | 同源桥接 primary support moderate | 1.0×0.4×0.6=+0.24 | 步骤 2 同源 G1 压制（桥接不得与直出叠加） | 0 |
| E-CX-4 | 命宫四化 secondary oppose strong | -(0.6×0.9×1.0)=-0.54 | 入账 | -0.54 |
| E-CX-5 | 命宫单星 secondary support strong | +(0.6×0.7×1.0)=+0.42 | 步骤 1 同宫与四化方向冲突，单星压制 | 0 |
| E-CX-6/7/8 | 三处 tertiary oppose strong（不同宫、不同源） | 各 -(0.3×1.0×1.0)=-0.30，T=-0.90 | 步骤 4 守卫封顶 | 合计 -0.26 |
| E-CX-9 | 流年 support primary strong | +0.80 | 步骤 0 layer 不符，只作背景 | 0 |

复算：PS=+0.80-0.54=+0.26；T=-0.90 经守卫 `T_counted=max(-0.90, -0.26)=-0.26`（超出 -0.64 记 suppressed）；net=0.00，S=0.00；正和 0.80、负和 0.80，冲突指数 1.00。判定：|S|<0.4 且冲突指数 >0.6 且 |S|<0.8 → 弃权，前台只出弃权句（§1.4.3）。对照：若无守卫，net=-0.64、S=-0.51，会被 tertiary 翻成弱负——守卫的作用正是把这种翻转改成“推到零、弃权”，方向翻转只能由 primary/secondary 反证完成。换作者按同管线必得同结果，因为每步都是机械规则、无自由裁量项。

#### 1.4.2 同 claim 内防重复计权（同源识别规则）

`source_group` 键 =（layer， 宫位， 核心星曜/四化集合）。下列情形判同源，只计一档：

1. **组合 ⊃ 单星 ⊃ 桥接**：组合规则的星集包含某单星、或桥接结论由同一组星推出 → 同组。优先级：带条件组合（1.0）> 四化落宫（0.9）> 带条件单星（0.7）> 桥接（0.4）；只计最高档，同档反向项先在组内净额、组贡献封顶为组内单条最大 |contribution|。
2. **四化与本星**：太阴化忌与太阴单星释义同组，不得叠加。
3. **借对宫与对宫本身**：借用证据与对宫独立证据同组。
4. **大限/本命同宫同星重读**：写不出大限独立信息时同组只计一次；写得出（大限四化、限宫叠宫等）须在 evidence 中明示独立信息字段才分开计。
5. 跨 claim 共享不去重（claim 相对角色不同），但须标 `shared_evidence` 且两条不得互称独立验证（见 C11-01/C11-02）。

#### 1.4.3 弃权后前台行为（统一，无例外措辞）

弃权（`abstain: true`，含 trace 断裂、过期、冲突、弱分）后 `frontend_status: abstain_notice_only`，前台只能出现两块、且必须分开：

1. **弃权句（唯一结论区内容）**：「这一点现有信号不足/相互冲突，我判断不了。」不得复述 statement 的方向性内容，不得用“弱信号 / 观察点 / 有这个倾向 / 可能……”等降级措辞变相输出原结论；statement 只留在账本内供审计。
2. **待核实提示（与结论分离，明确标注「待核实」）**：只写缺什么——如窗口未知、trace 断在何环、需补哪项输入、哪条规则待核出处。提示中不得含方向性判断或暗示（如不得写“待核实是否适合转管理”之外的倾向词，更不得写“初步看偏向……”）。

未弃权的弱档（|S|∈[0.4,0.8)）可发布但须标弱；S 为负的发布措辞按 §1.3 纪律④（只说不支持原 statement，不生成相反 claim）。

### 1.5 完整实例化：Round2 例11（转管理还是留专家岗）

原冻结结论拆为 3 条 claim。命盘为合成结构（天机、太阴、巨门各出现 2 次，backend-gap §2 已指出不合法），账本照录并标 `chart_validity: synthetic_unverified`——账本能暴露问题，不能修复命盘。

```yaml
case_id: R2-11
chart_validity: synthetic_unverified   # 未经 iztro 排盘；主星重复，待真排盘校验
question: 公司想让我带团队做管理，我自己更喜欢做专业。转管理会不会把我耗干，还是留专家岗更好？
claims:
  - claim_id: C11-01
    topic: 管理类型适配
    statement: 只适合专业型管理（带同专业小团队、保留专业决策权、以流程标准管事）
    layer: {primary: 大限, window: {start_age: 36, end_age: 45, expiry: "45岁大限结束"}, natal_background: true}
    conditions: [出生时辰准确, 管理岗保留专业决策权, 团队与本人同专业]
    exceptions: [岗位实际以人事考核/向上汇报为主时本条不成立，转 C11-02]
    forbidden_extrapolation: [不得推收入增减, 不得推健康消耗诊断]
    evidence:
      - {evidence_id: E11-01a, rule_id: R-GUANLU-TIANJI-JUMEN-01, palace: 官禄, stars: [天机, 巨门, 文昌],
         palace_role: primary, direction: support, strength: strong, bridge: none,
         weight_calc: "1.0×1.0×1.0 封顶0.8", contribution: +0.80}
      - {evidence_id: E11-01b, rule_id: R-MING-WUQU-TIANXIANG-01, palace: 命宫, stars: [武曲, 天相],
         palace_role: secondary, direction: support, strength: strong, bridge: none,
         weight_calc: "0.6×1.0×1.0", contribution: +0.60}
      - {evidence_id: E11-01c, rule_id: R-FUDE-TAIYIN-JI-01, palace: 福德, stars: [太阴], sihua: 化忌,
         palace_role: secondary, direction: support, strength: moderate, bridge: none,
         note: "职责边界不清时内在消耗——支持把边界写清这一限定，而非支持转管理本身",
         weight_calc: "0.6×0.9×0.6", contribution: +0.32}
      - {evidence_id: E11-01d, rule_id: R-GUANLU-TIANJI-JUMEN-01, palace: 官禄, stars: [天机, 巨门],
         palace_role: tertiary, direction: oppose, strength: moderate, bridge: author_inference,
         note: "调度表达亦可用于带队，放宽了专业型限定；与 E11-01a 同源组 G-官禄天机巨门，管线步骤2压制，不入账",
         shared_evidence: E11-01a, weight_calc: "raw -(0.3×0.4×0.6)=-0.07", contribution_counted: 0, suppressed_by: "步骤2同源去重"}
    conflict: {pos: 1.72, neg: 0.00, index: 0.00, adjudication: "管线步骤2：同源桥接反对项压制 counted=0；PS=1.72，T_counted=0"}
    score: {net: 1.72, S: 1.38, strength: 强, abstain: false, frontend_status: publishable}
    trace: "官禄格→R-GUANLU-TIANJI-JUMEN-01→E11-01a→C11-01→B组句1"
    unused_signals:
      - {signal: 天梁化权, reason: "未进入任何 claim；原依据未交代，按预声明记为与本主题无关，待规则补齐后复核"}
      - {signal: 左辅(命宫), reason: "原依据未解释；无对应规则，权重0，不得事后补义"}
      - {signal: 夫妻太阴化忌→牵动家庭时间, reason: "桥接推断且太阴与福德重复出现；降为背景提示，不入分"}
      - {signal: 父母紫微, reason: "与本claim主题无关（预声明）；A4阴性对照改此宫，计分集不变"}
  - claim_id: C11-02
    topic: 纯行政管理消耗风险
    statement: 去掉专业判断、只剩排期考核与向上包装的纯行政管理，消耗风险高
    layer: {primary: 本命, window: {start: null, end: null, expiry: null}, note: "长期倾向，非某年事件；前台须如此标注"}
    conditions: [岗位确实剥离专业决策权]
    exceptions: [本人实际享受人事协调时不成立]
    evidence:
      - {evidence_id: E11-02a, rule_id: R-MING-WUQU-TIANXIANG-01, palace: 命宫, stars: [武曲, 天相],
         palace_role: primary, direction: support, strength: strong, bridge: none, contribution: +0.80, shared_evidence: E11-01b}
      - {evidence_id: E11-02b, rule_id: R-FUDE-TAIYIN-JI-01, palace: 福德, stars: [太阴], sihua: 化忌,
         palace_role: secondary, direction: support, strength: moderate, bridge: none, contribution: +0.32, shared_evidence: E11-01c}
    conflict: {pos: 1.12, neg: 0.00, index: 0.00, adjudication: "无反证；但证据与 C11-01 高度共享，两条不可当独立验证"}
    score: {net: 1.12, S: 0.90, strength: 中, abstain: false, frontend_status: publishable}
    trace: "命宫格→R-MING-WUQU-TIANXIANG-01→E11-02a→C11-02→B组句2"
  - claim_id: C11-03
    topic: 留专家岗条件 / 阶段任务
    statement: 留专家上限不低，但需外部可见度与可积累资产；完全回避协调可能错过阶段任务（弱信号）
    layer: {primary: 大限, window: {start_age: 36, end_age: 45, expiry: "45岁大限结束"},
            liunian: {signal: "流年官禄逢文昌", window: unknown, expiry: unknown,
                      note: "原案例未给流年年份，按管线步骤0不得作时段断言，仅作背景"}}
    conditions: [专家通道真实存在]
    evidence:
      - {evidence_id: E11-03a, rule_id: R-QIANYI-TAIYANG-01, palace: 迁移, stars: [太阳],
         palace_role: secondary, direction: support, strength: moderate, bridge: none, contribution: +0.25}
      - {evidence_id: E11-03b, rule_id: R-CAIBO-TIANFU-01, palace: 财帛, stars: [天府],
         palace_role: tertiary, direction: support, strength: moderate, bridge: none, contribution: +0.13}
      - {evidence_id: E11-03c, rule_id: null, palace: 官禄, stars: [天机, 巨门],
         palace_role: tertiary, direction: oppose, strength: weak, bridge: author_inference,
         note: "原依据自标弱信号，B组曾静默丢弃；账本要求留痕入分-0.04；本claim整体弃权，前台按§1.4.3只出弃权句",
         contribution: -0.04}
    conflict: {pos: 0.38, neg: 0.04, index: 0.11, adjudication: "管线步骤1桥接与直出无同宫冲突，桥接以tertiary入账-0.04；PS=+0.25，T=+0.09"}
    score: {net: 0.34, S: 0.27, strength: 弃权区, abstain: true, abstain_reason: "|S|<0.4", frontend_status: abstain_notice_only}
    trace: "迁移格→R-QIANYI-TAIYANG-01→E11-03a→C11-03→（无前台句；statement 隔离，前台只出弃权句+待核实提示，见§1.4.3）"
    frontend_notice: {abstain_sentence: "这一点现有信号不足/相互冲突，我判断不了。", pending_verification: "流年信号缺年份窗口；专家通道是否存在待本人确认"}
```

实例化暴露的三个原问题（账本的直接收益）：①原“强度：中”其实是三条不同强度（强/中/弃权）被压成一个标签；②C11-01 与 C11-02 共享同一批证据，表面两条结论、实为一份证据；③流年信号无年份窗口，按管线步骤 0 只能作背景——原 B 组干脆不提时段，账本把“不提”变成显式记录。另：E11-01d 原稿曾以 -0.07 入账，整改后按同源去重压制为 0，C11-01 的 S 由 +1.32 修订为 +1.38，消融 A1/A4 基线随之修订（§3.2）。

---

## 2. 四缺陷最小修改方案（不重构，只加约束）

| 缺陷 | 最小改动点 | 验证方法（通过标准） | 成本 |
|---|---|---|---|
| 单星词典（§3） | 释义句式强制改写为 §1.2 条件规则：每条规则必填 condition/counterexample/source；裸词典 reliability=0 自动不入分；桥接必填 `bridge` 标注 | 抽 13 例全部依据句，逐句映射 rule_id；无条件规则占比须为 0；巨门类同星翻转须能由 condition 差异解释，解释不了的登记为规则缺陷数 | 规则登记表 1 份；13 例回填约 0.5–1 人日；此后每例 +10 分钟 |
| 多宫平行罗列（§4） | 每条 claim 预声明 primary/secondary/tertiary 宫与对宫处理方式；三方四正集合须按地支几何校验（无地支则标 `unverified` 不入分）；`unused_signals` 必填 | 同一 claim 两名作者独立标 palace_role，一致率 ≥80% 才算可复现；集合几何校验脚本对 13 例跑一遍，错误集合数清零或全标 unverified | 标注规范半页 + 校验脚本小；双人标注 13 例约 2 小时 |
| 三层塌缩（§5） | claim 主层三选一 + window/expiry 必填；大限宫与本命焦点宫重合时须写“大限独立信息是什么”，写不出则该证据只计一次（防同星重读加权）；流年无年份自动降背景 | 13 例 claim 逐条查 layer/window 完整率=100%；过期 claim 混入前台数=0（机械扫描）；大限独立信息为空的证据占比逐轮下降 | schema 校验器小；回填 13 例约 2–3 小时 |
| 矛盾无裁决（§6） | 引入 §1.3 计分 + §1.4 裁决顺序 + 弃权阈值；弱信号丢弃必须留痕（入分或明示弃用理由）；“两边都对+条件化”结论须拆成两条 claim 分别计分 | 构造支持/反对各 2 条的冲突样本 ≥5 个，看裁决结果是否由规则唯一决定（换作者同结果）；弃权率报告（合成例可为 0，但须证明阈值能触发——用 §3 消融的近零分样本验证） | 规则文本 1 页；冲突样本构造约半日 |

追溯断裂（§7 第二级）不单列工程：由 `trace` + `rule_id` + `unused_signals` 三字段在上述改动中顺带闭合；验收为随机抽 claim 能在 1 分钟内指回命盘格与规则，断裂率逐轮报告；断裂 claim 前台只能出弃权句+待核实提示（§1.4.3），抽查前台文本中 statement 方向性复述须为 0。

明确不做（防范围膨胀）：不建规则引擎、不做格局库、不调权重去“拟合”已知结论——权重一经预声明，改动须版本化并重跑消融，否则计分沦为事后叙事的数字外衣。

---

## 3. 反事实消融：设计与小批量试跑

### 3.1 设计（防事后解释）

- **单变量**：每组只改一处（改星 / 改四化 / 改宫位主星 / 改无关宫作阴性对照），原问与其余配置不变。
- **预注册**：预期方向、幅度区间、判定标准在生成消融结论前落盘并哈希（`ablation-prereg.md`，版本/时间记录见文首与该文件附录；git 提交为整改时补提交，证明力限定见文首）。判定（预注册原文）：`|ΔS|≥1.0` 且符号翻转/跨 0 = 结论变；`|ΔS|≥0.5` 不跨 0 = 强度变；`|ΔS|<0.5` = 不变。注意判定类别与强度档（§1.3 区间）是两件事，须分开报告（如 A2 判定“不变”但强度档由中降弱）。预期落空如实记，不改口径；与预注册的对应逐组写在 §3.2 各组表末行。
- **生成方式**：消融结论只由“变异配置 + 账本规则计分”机械得出，不回看原冻结结论措辞。**隔离限制**：同一作者执行，非真隔离、非独立模型；且权重/规则为自拟——本试跑测的是**账本算术对配置变化的敏感性**，不是 v3.3 后台的敏感性，更不是预测效力。给对立规则赋负分本身就内建了“会变”，此循环性必须明说：真测试须由未见预期的独立生成者（或真实 v3.3，待 SSH 通）只拿变异命盘+原问生成，再盲评方向。

### 3.2 试跑结果（4 组：3 敏感预期 + 1 阴性对照）

| 组 | 单变量改动 | 目标 claim | S 前 → 后 | ΔS | 判定（预注册标准） | 与预注册对照 |
|---|---|---|---|---|---|---|
| A1 改星 | 例11 官禄 天机巨门+文昌 → 紫微破军+火星 | C11-01 只适合专业型管理 | +1.38 → +0.10 | −1.28 | 强度变（大幅，落入弃权区，未跨 0） | **预期获支持**：预注册预期下降 ≥1.0、结论变或强度大幅变；实际强度大幅变+弃权，未翻转成相反结论 |
| A2 改四化 | 例12 太阴化忌 → 太阴化禄 | 当场让步、事后按公平复盘 | +0.88 → +0.45 | −0.43 | 不变（\|ΔS\|<0.5）；强度档另由中降弱 | **预期未获支持**：预注册预期下降 0.5–1.0，实际 0.43，未达区间 |
| A3 改宫位主星 | 例13 夫妻 紫微天府 → 廉贞贪狼 | 平淡与结构相容、可慢慢升温 | +1.31 → +0.03 | −1.28 | 强度变（大幅，落入弃权区，未跨 0） | **部分未获支持**：下降 ≥1.0 达标；预注册预期“并跨 0、结论变”未发生 |
| A4 阴性对照 | 例11 父母 紫微 → 天梁（未入任何 claim） | C11-01 同 A1 | +1.38 → +1.38 | 0.00 | 不变 | **预期获支持**（算术层面；为何不变及循环性见 A4 明细） |

以下逐组给可复算材料：基线证据明细、单变量操作、前后 S 复算、预期 vs 实际。规则均为本项目自拟合成规则（`source: author_synthesis`，未验证）；contribution 按 §1.3 显示 2 位小数入账。A2/A3 的 layer/window 未随原稿消融材料给出，下表复算的是原稿已给的角色/权重，S 仅作算术对照；按管线步骤 0，layer/window 缺失时前台发布资格未核、应弃权，此材料缺口如实登记，不补造。

#### A1 改星（例11，目标 C11-01）

基线即 §1.5 C11-01 全表：E11-01a 官禄天机巨门文昌组合 primary +0.80（封顶）、E11-01b 命宫武曲天相 secondary +0.60、E11-01c 福德太阴化忌 secondary +(0.6×0.9×0.6)=+0.32、E11-01d 同源桥接 raw -0.07 经步骤 2 压制 counted=0。net=1.72，S=0.8×1.72=+1.38（强，publishable）。
操作：仅把官禄宫配置换为紫微破军+火星；E11-01a 的组合规则 `R-GUANLU-TIANJI-JUMEN-01` 不再触发，改由对立合成规则 `R-GUANLU-ZIWEI-POJUN-HUOXING-01`（primary oppose strong，1.0×1.0×1.0 封顶）入账 -0.80；同源桥接 E11-01d 随原配置消失；E11-01b、E11-01c 不变。
复算：net=-0.80+0.60+0.32=+0.12，S=+0.10，ΔS=-1.28。|S|<0.4 → 弃权，前台只出弃权句+待核实提示，不得翻成“适合纯管理”（§1.3 纪律④、§1.4.3）。预注册对应：目标 claim 预注册原文写“只适合专业型管理/纯行政消耗高”两条，本次只对 C11-01 计分，C11-02 未做消融，登记为对应缺口；预期“下降 ≥1.0，结论变或强度大幅变”——实际强度大幅变，获支持。

#### A2 改四化（例12，目标「当场让步、事后按公平复盘记账」）——预期未获支持

| evidence | 规则（合成） | 角色/方向 | 计算式 | 基线 counted | 操作后 counted |
|---|---|---|---|---|---|
| E12-a 命宫天同太阴化忌 | R-MING-TONGYIN-JI-01 | primary support moderate | 1.0×0.9×0.6 | +0.54 | 化忌→化禄，该规则停用；化禄无对应规则、按缺席≠反证记 0（不记负） |
| E12-b 福德巨门 | R-FUDE-JUMEN-01 | secondary support strong | 0.6×0.7×1.0 | +0.42 | +0.42 不变 |
| E12-c 迁移天相 | R-QIANYI-TIANXIANG-01 | tertiary support moderate | 0.3×0.7×0.6 | +0.13 | +0.13 不变 |
| E12-d 公平标准桥接 | bridge: author_inference | secondary support moderate | 0.6×0.4×0.6 | +0.14 | +0.14 不变（与直出同向，未被压制；同源组独立于 E12-a） |
| E12-e 田宅破军 | R-TIANZHAI-POJUN-01 | tertiary oppose moderate | -(0.3×0.7×0.6) | -0.13 | -0.13 不变 |

复算：基线 net=0.54+0.42+0.13+0.14-0.13=1.10，S=+0.88（中）；操作后 net=0.56，S=+0.45（弱），ΔS=-0.43。预注册对应：预期下降 0.5–1.0、强度变不翻转——**实际 Δ 未达区间，预期未获支持**，按预注册判定类别记“不变”（|ΔS|<0.5），同时强度档由中降弱，两者分开报告。原因：化禄只使首项归零、不产生负分，其余冗余证据仍在，单四化翻转被吸收。另登记材料差异：预注册预期理由写“福德巨门、官禄天府/财帛武曲仍在”，但原稿计分表实际用的是迁移天相、公平桥接、田宅破军，官禄天府/财帛武曲未入账也未列 unused_signals；本次按原稿计分表复算，差异不事后改预注册。

#### A3 改宫位主星（例13，目标「平淡与结构相容、可慢慢升温」）

基线（整改补齐，原稿只有汇总）：

| evidence | 规则（合成） | 角色/方向 | 计算式 | 基线 counted | 操作后 counted |
|---|---|---|---|---|---|
| E13-a 夫妻紫微天府 | R-FUQI-ZIWEI-TIANFU-01 | primary support strong | 1.0×1.0×1.0 封顶 | +0.80 | 夫妻换廉贞贪狼，改由 R-FUQI-LIANZHEN-TANLANG-01 primary oppose strong 入账 -0.80 |
| E13-b 命宫天梁化禄 | R-MING-TIANLIANG-LU-01 | secondary support strong | 0.6×0.9×1.0 | +0.54 | +0.54 不变 |
| E13-c 福德天同 | R-FUDE-TIANTONG-01 | secondary support strong | 0.6×0.7×1.0 | +0.42 | +0.42 不变 |
| E13-d 现实无连接桥接 | bridge: author_inference | tertiary oppose strong | -(0.3×0.4×1.0) | -0.12 | -0.12 不变 |

复算：基线 net=0.80+0.54+0.42-0.12=1.64，S=+1.31（强）；操作后 net=-0.80+0.54+0.42-0.12=+0.04，S=+0.03，ΔS=-1.28，落入弃权区。预注册对应：预期下降 ≥1.0 并跨 0、结论变——下降达标，跨 0 未发生，**“结论变”预期未获支持**；账本输出为弃权句，不得自动翻成 D 组式“不宜将就”（§1.3 纪律④）。

#### A4 阴性对照（例11 父母紫微 → 天梁，目标 C11-01）

基线同 A1（S=+1.38）。操作只改父母宫主星。父母宫未进入 C11-01/C11-02/C11-03 任何 evidence 行、不属任何 source_group、无规则触发，计分集与管线每步输入均不变，故 net 仍 1.72、S=+1.38、ΔS=0.00——这是**由构造保证的不变**：账本只对入账证据计分，无关宫变化在算术上不可能漂移。它证明计分算术的特异性，不证明生成特异性：独立生成者拿到变异盘是否会改用父母宫叙事，未测（§3.3.3）。整改补登：父母紫微应列入 C11-01 的 unused_signals（理由：与本 claim 主题无关，预声明），原稿漏列，登记为材料缺口。

### 3.3 如实解读（不夸大）

1. **敏感**：主宫主星替换（A1/A3）使 S 大幅移动并触发弃权——账本算术对核心配置敏感，且敏感的方式是“降级/弃权”而非“自动翻转成相反结论”。这与 D 组构造（整盘错配+整段相反结论）不同：单变量变化在真实推演中更可能先造成不确定，而非干净翻转；若未来真后台单换一星就整段翻转，反而应怀疑其在迎合配置叙事。
2. **不敏感**：单四化翻转（A2）被冗余证据吸收，Δ=-0.43 未达预注册 0.5–1.0 区间，记预期未获支持（判定类别“不变”，强度档中→弱分开报告）。这是设计信息而非失败：它提示“化忌是核心判据”这类说法在现权重下不成立——要么承认判据是多证据合流，要么调高四化权重并版本化重测，二选一，不得口头保留“核心”而账面不支撑。
3. **特异性**：阴性对照 Δ=0，但该不变由计分构造保证（无关宫不在计分集内，见 A4 明细），只证明算术特异，不证明生成特异——独立生成者拿到变异盘是否也只改该改的，未测。
4. **循环性警告**：A1/A3 的大 Δ 部分来自“给对立组合赋 −0.80”这一自拟规则，属内建敏感。本试跑的合法结论仅限：账本能把敏感/不敏感/弃权显式算出来并留痕，预注册能抓住预期落空（A2、A3 未翻转）。后台是否真对星曜组合敏感，仍待独立生成 + 真命盘（iztro）+ 真实 v3.3（SSH 通后）按同一预注册协议复测；在此之前不得宣称“组合影响结论已验证”。

### 3.4 下一轮消融协议（真测试版）

真命盘（iztro 合法盘）≥10 例 × 每例 2 组单变量（1 敏感预期 + 1 阴性对照）；生成者未见预注册与原结论，只拿变异盘+原问；盲评方向分与账本 S 对照；预注册须在生成前 git 提交并把提交哈希/时间记入 ledger（本轮补提交的证明力限定见文首，下一轮不得重演）。判定系统敏感的标准：敏感组方向移动率显著高于对照组，且移动方向与预注册一致——达不到则结论为“后台对组合不敏感/叙事拟合”，如实报告。

---

## 4. 完成 / 发现 / 消耗

- **完成**：账本 schema（claim 字段、条件规则、权重、六步计分管线含同源去重与 tertiary 方向守卫、弃权阈值与统一前台行为、桥接标注、追溯链）+ 例11 三条 claim 完整 YAML 实例化 + CX-01 可复算冲突实例；四缺陷最小修改表（改动点/验证/成本）；消融预注册哈希与 git 版本记录（证明力限定见文首）+ 4 组试跑逐组可复算明细（≥3 组要求，含阴性对照）。
- **发现**：①原“强度：中”是强/中/弃权三档的压缩，弱信号静默丢弃在账本下必须留痕；②单变量消融的典型结果是落入弃权而非翻转，单四化翻转被冗余吸收、A2 预期未获支持、A3 跨 0 预期未获支持——“核心判据”说法需账面支撑；③本试跑只证账本算术敏感+特异，循环性未除，真后台敏感性未测。
- **未做/阻塞**：真实 v3.3 未跑（SSH 阻塞）；真命盘、独立生成、双人标注均未做，协议已备（§3.4）。
- **消耗估算**：本子任务约 1.6 万 Token（读材料约 0.9 万 + 写作约 0.7 万），在约 3 万预算内。
