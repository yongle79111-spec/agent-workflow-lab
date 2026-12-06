# WB-003 r3 执行说明（二次返工轮）

## 0.0 开工前复述确认（任务单要求：先复述，写进 run.md 开头，再开始干活）

> 本节在开始任何返工操作之前写入。以下内容为我对 `tasks/WB-003-r3.md` 的理解；复述完才开始动手。

### 0.0.1 r2 为什么没通过（Codex 终审三点返工要求）

- r2 已完成执行并通过一审（一审 PASS），但 **Codex 终审不通过**，须再返工一轮（r3）。终审 session 01a24d92-72c8-7401-b47a-8aae2c129979，模型 gpt-6.1-terra，58,879 tokens；全文应在 main 的 `reviews/WB-003/r2.md`，本地 E 盘工作区未找到该文件（仅有 `reviews-WB-003-r2.md`，是一审 Muse 的 PASS 记录），故以 r3 任务单逐字列出的三项验收标准为准。
- Codex 终审三点返工要求：
  1. **① E25 定性错误**：E25 明示是**搜索索引摘录**，不是直接取得的官方页面；它支持叠加口径（600+1500），却未证明设备权益持续三年。把它标为“独立证据”、把三年适用称为已核实，证据不足。要改标为“引用（搜索索引摘录）”，写明能证明什么、不能证明什么；尝试核实三年有效期，找到可复现原文才叫已核实，找不到就把 TicNote 三年适用明确设为条件假设，把第 2–3 年 1500 分钟/月 Pro 权益及相关费用从“已知”移到“条件试算”，comparison.md / CSV / 异常记录同步改口径，run.md 注明选了哪条及原因。
  2. **② 补充完整月度数据及核验脚本，重新独立核对全部汇总**：r2 的 verify.md 只附少量月度行，无法独立验证全部 12/36 个月之和，一审声明不能替代本次复算。要在 verify.md 新增紧凑月度金额表：32 个方案×场景 × 36 个月 × 已知小计/条件试算合计两列 = **2304 个数字**，CSV 格式，一行一个方案×场景，列头为“方案、场景、m1_已知、m1_条件合计、……、m36_已知、m36_条件合计”，约 40KB，用脚本生成、禁止手填，数字须与 cost-model.csv 月度行逐项一致；核验脚本用 Decimal 精确运算（禁止 float），从月度行重算全部 32 个三年汇总与 96 个年度汇总，逐行列出“月度行之和 vs 汇总值、是否一致”；保留 r2 的 128 行汇总核验表，任一不一致都要列出并修正 CSV，不得只报通过。
  3. **③ 逐项修正证据与正文不匹配、截断链接及无依据的“已核实”表述**：E8 原文撑不起报告所称“导出 Word/PDF”，要么补能支撑的原文+存档，要么弱化/删除该表述并注明；E15 缺 600 分钟赠送原文，到 r1 登记册找回来（原文、链接、适用型号），站不住则改条件假设；截断链接（如 `union-click.jd.com/jdc?…`）逐项恢复，恢复不了写明“链接不完整，仅作引用索引”或改用可访问替代来源；逐项复核 comparison.md 与 run.md 所有“已核实”表述，无独立证据支撑的改为“条件试算”或“未核实”并同步异常记录；E1–E25 逐项核对引用与内容、类型标注（独立证据/引用/假设）。

### 0.0.2 本轮要改什么（只做返工，不重抓全部证据）

- **E25 定性**：类型从“独立证据（厂商官方会员页）”改为“引用（搜索索引摘录）”；写明能证明 600+1500 叠加口径、不能证明三年有效期；尽力核实三年有效期，按结果二选一并记入 run.md。
- **CSV 口径**：只动“三年有效期”这一项的定性。若核实不到，把 TicNote 第 2–3 年 Pro 年费（578×2=1156 元，出现在第 13、25 月）从“已知费用小计”移到“条件试算费用”；**各月/各年/三年合计金额一律不变**，只换已知/条件的口径标签。r2 已进条件试算的 TicNote 设备费 1299.10 与加时包不动；已核实的 578 元/年**单价本身**与第 1 年 578 元不误移。
- **verify.md**：保留 r2 的 128 行汇总核验表（按新 CSV 重算），新增脚本生成的 2304 数字紧凑月度金额表；核验脚本用 Decimal 从月度行重算全部汇总，逐行列出比对结果，不一致必须列出并修 CSV。
- **证据与正文**：E8 导出表述按原文弱化/删除；E15 恢复 600 分钟原文；恢复 E10/E14/E17 等截断的京东 union-click 完整链接；“已核实”表述逐项复核；E1–E25 编号与类型逐项核对；异常记录同步更新（新增针对本轮三项的条目）。
- **不改**：评分仍五维全部“未评分”、总分不计算；购买结论仍“未证实”、不输出购买推荐；用户真实需求、框架口径不变；不重新抓全部证据；不改 r1/r2 已核实项的数字（仅按①要求换口径标签）；E 盘非 git 仓库，只写本地文件，不提交 git。

### 0.0.3 交付物是哪五个（全部写到 r3 目录）

1. `comparison.md` —— 在 r2 基础上修订（E25 引用口径、TicNote 三年条件假设、E8 导出表述弱化、其余“已核实”表述同步修正；购买结论“未证实”；评分“未评分”）。
2. `cost-model.csv` —— 在 r2 基础上修订（只按①调整 TicNote 第 2–3 年 Pro 年费的已知/条件标签；其余数字不变）。
3. `run.md` —— 本文件（开头复述确认 + 三项返工逐项说明 + 证据登记册复核 + 异常记录更新）。
4. `verify.md` —— 在 r2 基础上修订（保留 128 行汇总核验表，新增 2304 数字紧凑月度金额表）。
5. `evidence/` —— 新增存档（E25 三年有效期核实结果、E8 导出支撑、E15 恢复原文等；按证据编号命名，登记册写明存档文件名；抓不到存档写明原因）。

### 0.0.4 写到哪个目录

`E:\WorkBuddyLab\agent-workflow-lab\results\WB-003\r3\`（E 盘工作区不是 git 仓库，只写本地文件，不用提交 git）。

### 0.0.5 红线（全程遵守）

不下单、不联系卖家、不提交任何表单；不知道的写“未核实”，不许填零冒充、不许用不完整成本冒充完整总价、不许编造价格和条款。

---

## 1. 执行方法与范围（r3）

1. 先写入第 0.0 节复述，再开始返工；输入文件（r1/r2 结果、任务单、简报、框架、一审记录）只读，未改动。
2. 证据补充（仅针对三项返工所需，未重抓全部证据）：`WebFetch` 抓取 TicNote 官方商店套餐页（ticnote.eu/pages/plans，取得全文）与讯飞相关页；`WebSearch` 检索 TicNote 三年有效期与讯飞导出原文；E15 原文从 r1 登记册恢复。**全程只读检索，未下单、未联系卖家、未提交任何表单。**
3. 成本模型：在 r2 脚本基础上只改 TicNote 三年有效期口径，生成 1280 数据行（1152 月度 + 96 年度 + 32 三年）+ 1 表头 = 1281 行。
   - 生成脚本：`C:\Users\TUF\.codebuddy\projects\wsl.localhost-Ubuntu-root\wb-003-r3\gen_cost_model_r3.py`
   - 核验脚本：`C:\Users\TUF\.codebuddy\projects\wsl.localhost-Ubuntu-root\wb-003-r3\verify_cost_model_r3.py`（Decimal 精确运算，禁止 float；只读 CSV，重算汇总并生成 verify.md 与紧凑月度表）
   - 复算方法：在脚本目录执行 `python verify_cost_model_r3.py`，控制台输出 `checks / comparisons / monthly-table numbers / problems` 并重新生成 `verify.md`。
4. 评分与结论：**未改动**——五维全部“未评分”、总分不计算、购买结论“未证实”，不输出购买推荐。
5. 框架与任务单冲突：未发现冲突；任务单明确“框架为准”，如有冲突以框架为准。
6. E 盘工作区非 git 仓库，只写本地文件，未执行任何 git 操作。

---

## 2. 成本模型口径（r3：在 r2 双列上只动 E25 三年有效期一项）

### 2.1 三列定义（沿用 r2，未改）

| 列 | 含义 |
|---|---|
| `已知费用小计元` | 只含已核实费用：飞书 69/138 元、补差价升级示例 1449、安克第 7–36 月 69 元/月、Plaud 339 元/年、TicNote **第 1 年** 578 元。 |
| `条件试算费用元` | 设备挂牌/参考价 + 条件单价产生的费用：讯飞按 0.33 元/分钟的超量费、TicNote 加时包；**r3 新增：TicNote 第 2–3 年 Pro 年费 578×2=1156 元**。 |
| `条件试算合计元` | = 已知费用小计 + 条件试算费用。**等于 r1/r2 原三年/年度数字**，仅标签由“已知”改为“条件试算合计”。 |
| `AI点数费元` | 一律“未核实”，**不按零计**，不并入任何小计/合计。 |

> **绝不把“条件试算合计”当成已知总价来比较或排名**。各方案缺失的未核实项不同（尤其 AI 点数费全部未核实、飞书/安克/Plaud 超量费未核实），不完整小计不可相互比较得出“最便宜”结论。

### 2.2 E25/E26 核实结果与 (a)/(b) 选择（本轮核心）

**先说结论：E25 走“改标引用 + 条件假设”路线，不走“已核实”路线。**

- **为什么不能标“已核实”**：E25 是 WebSearch 搜索索引快照，r2 自己都写明“WebFetch 两次返回加载中/Loading…、无完整页面存档”，把它标为“独立证据”证据不足（Codex 终审①）。
- **核实尝试**：`WebFetch` 成功取得 TicNote 官方商店页 `https://ticnote.eu/pages/plans` 全文，存档为 `E26-TicNote官方套餐页三年有效期-20261207.html`；关键原文：
  - “Every TicNote Card and TicNote Pods comes with the Plus plan free for three years.”
  - FAQ：“Plus is free for three years after you activate your device, with 600 transcription minutes and 1,500 AI credits every month. After three years you can still record audio, and the free plan includes 300 minutes a month without AI credits.”
  - “Plus is free for three years after you buy a TicNote device. Pro and Business are billed monthly or yearly.”
  - Pro：“$19.99 / month or $79 / year … 1,500 + 600 minutes a month”
- **核实结论**：官方原文只证实 **600 分钟/月设备专享（Plus）免费三年**；**1,500 分钟/月 Pro 是按年付费订阅**，没有“免费三年/三年有效期”的原文（且 Plus 的 1,500 是 Shadow AI credits，与 Pro 的 1,500 transcription minutes 是两本账，不可混用）。因此“600+1500=2100 分钟/月全程三年”**不能称为已核实**。中文站 `ticnote.cn` 两页 WebFetch 仍返回“加载中”，未能取得全文；区域定价（$79/年 vs 国内 578 元/年）有差异，已注明。
- **选了哪条、为什么**：选 **(b) 条件试算**，不把三年适用称已核实。理由：能复现的官方原文只覆盖 600 分钟那部分；1500 分钟 Pro 的三年适用无原文，属于 r2 自己也承认的未核实项。按任务①“找不到就设条件假设并移口径”，把第 13、25 月的 578 元从已知移到条件试算。**不移动** 578 元/年单价本身（E18+E25 可核）、**不移动**第 1 年 578 元（首年适用无争议）、**不移动** r2 已在条件试算的设备费 1299.10 与加时包。

| 项目 | 选择 | 依据与说明（r3 变化加粗） |
|---|---|---|
| 讯飞 0.33 元/分钟超量费 | (b) 条件试算 | E24（讯飞听见官方帮助中心）单价可复现；但全量按机器快转计费/会员替代/首年不限量是否含 AI 纪要未核实。 |
| 讯飞设备 999 元 | (b) 条件试算 | E6 京东参考价，非实时实付。 |
| 安克设备 999 元 | (b) 条件试算 | E10 京东挂牌价，非实付。 |
| Plaud 设备 1249 元 | (b) 条件试算 | E14 京东旗舰店挂牌价，非实付。 |
| TicNote 设备 1299.10 元 | (b) 条件试算 | E17 京东臻选版挂牌价，非实付（r2 已如此，未改）。 |
| TicNote 加时包（48/88/168 元） | (b) 条件试算 | E18 仅第三方收录 App Store 内购价；官方页未给价与规则。 |
| **TicNote 第 2–3 年 Pro 年费 578×2** | **(b) 条件试算（r3 新移）** | **E25 仅索引摘录；E26 官方页只证实 600 分钟三年免费，1500 分钟 Pro 为按年付费订阅、三年适用未核实 → 设条件假设。** |
| TicNote 600+1500=2100 分钟/月叠加 | (a) 额度口径可核 / 三年适用(b) 条件假设 | 叠加口径由 E25 索引 + E26 官方页相互印证；600 分钟三年经 E26 核实；1500 分钟三年适用为条件假设。额度列不进费用小计。 |
| 飞书 69/138 元会员费 | (a) 核实 | E1 多源一致，有存档。 |
| 飞书补差价升级示例 1449 元 | (a) 核实 | E4 飞书帮助中心示例；“补差价具体算法”仍未核实，按示例建模。 |
| 安克第 7–36 月 69 元/月 | (a) 核实 | E11/E13 多源一致，有存档。 |
| Plaud 339 元/年 | (a) 核实 | E15 国内多源一致；与 HK$788/USD99.99 冲突，取国内口径。 |
| TicNote 578 元/年单价 + 第 1 年 578 | (a) 核实 | E18 + E25 交叉；单价与首年适用不误移。 |
| Plaud 购机 600 分钟赠品（E15） | 条件假设 | E15 海外官方原文已恢复，但周期/国内适用未核实，仅作额度说明，不进成本。 |
| AI 点数/纪要扣费 | 未核实 | 所有方案均未核实，不按零计，不并入小计/合计。 |

### 2.3 分钟取整与建模假设（沿用 r1/r2，未改）

- 讯飞超量“不足一分钟按一分钟算”（E7/E24），输入为整数分钟。
- TicNote 加时包按最优整包组合（DP），不足 1000 分钟按 1000 分钟包计。
- 其他方案超量计费取整规则未核实，按整数分钟记录，不虚构单价。
- 金额一律元，2 位小数，Decimal 精确运算，ROUND_HALF_UP。
- 公司额度按未核实处理，“公司额度分钟”列为 `0(未核实不抵扣)`；个人新增支出口径不抵扣。
- 消耗顺序（公司额度→个人会员→设备赠送）为 brief 建模假设，无外部证据；因公司额度按 0 计，实际生效为“个人会员→设备赠送”。
- 生活录音与 Muse 对话按框架单列，未并入任何方案成本。

---

## 3. 三项返工逐项说明

### ① E25 定性错误 —— 已完成（走条件假设路线）

- E25 类型从“独立证据”改为 **“引用（搜索索引摘录）”**，存档 `E25-TicNote官方会员方案-20261207.html` 同步改写：写明“能证明 600+1500 叠加口径、不能证明三年有效期”。
- 核实尝试与结论见 2.2；新增 **E26**（TicNote 官方商店页，WebFetch 全文，独立证据）与存档 `E26-TicNote官方套餐页三年有效期-20261207.html`。
- CSV：仅 TicNote 第 13、25 月的 578 元从“已知费用小计元”移到“条件试算费用元”；用脚本重生成，与 r2 逐行比对确认 **40 处差异全部是 TicNote 的已知/条件两列，`条件试算合计元` 零差异**（合计金额不变）。
- comparison.md 2.1/2.2/构成表、4.2、五、run.md 2.2/5 同步改口径；异常新增 A16。
- 已核实项未误移：578 元/年单价、第 1 年 578、设备 1299.10、加时包原状。

### ② 完整月度数据及核验脚本 —— 已完成，核验通过

- `verify.md` 第一、二节保留 r2 的 **128 行汇总核验表**（按 r3 CSV 重算），每行 3 列逐项列出“月度行之和 vs 汇总值、是否一致”；**384 项比对全部一致**，0 处不符。
- 第三节新增**紧凑月度金额表**：列头 `方案,场景,m1_已知,m1_条件合计,…,m36_已知,m36_条件合计`，32 行 × 72 数字 = **2304 个数字**，由 `verify_cost_model_r3.py` 直接读取 CSV 月度行生成（禁止手填），与 CSV 逐项一致。
- 核验脚本用 **Decimal**（禁止 float）从月度行重算全部 96 年度 + 32 三年汇总；重跑命令见第 1 节。核验输出：`checks: 128, comparisons: 384, monthly-table rows: 32, numbers: 2304, problems: 0`。
- 任一不一致都会列入“不一致清单”并须修正 CSV；本轮无不一致。

### ③ 证据与正文不匹配、截断链接、“已核实”表述 —— 已完成

- **E8**：未找到能支撑“导出 Word/PDF”的原文；按原文弱化为“录音导音频文件（Type-C 直连拷贝）、转写与总结以文本文档导出、可发微信/邮件/存入自有文件夹”，comparison.md 对比表与第三节、run.md 登记册同步改；存档 `E8-讯飞导出能力原文-20261207.html`；异常 A17。
- **E15**：从 r1 登记册找回购机 600 分钟原文 “Enjoy 600 free transcription minutes with your purchase……automatically included.”，来源 `https://sea.plaud.ai/th-th/pages/edm-welcome-flow`，适用型号 Plaud Note Pro；因周期/国内适用未核实，标为**条件假设**，存档 `E15-Plaud600分钟赠品原文-20261207.html`；异常 A18。
- **截断链接**：E10/E14/E17 的 `union-click.jd.com/jdc?…` 从 r1 登记册逐字恢复完整 URL（见第 4 节登记册与 `evidence/链接恢复-E10-E14-E17-20261207.txt`）；未恢复的没有，故无“仅作引用索引”项。
- **“已核实”表述复核**：逐项核对 comparison.md 与 run.md。处理口径：有登记册条目（原文+链接，且有存档或多源交叉）支撑的费用/额度保持“已核实/可核”；只有 E25 索引快照支撑的三年适用降为“条件假设”；E8 导出能力按原文弱化；E15 600 分钟降为条件假设。详见第 5 节 A16–A18 与登记册类型列。
- **E1–E25 编号与类型**：逐项核对引用与内容是否对得上，无错位；类型逐项复核并更新（E25 改“引用”，E24 保持“独立证据”，新增 E26“独立证据”，E21–E23 保持“假设”）。登记册见第 4 节。

---

## 4. 证据登记册（原文 / 链接 / 类型 / 存档 / 适用型号 / 状态）

抓取时间：r1 条目 2026-12-06；r2 补充 2026-12-07；r3 补充核对 2026-12-07。原文为逐字摘录或紧邻上下文的最小必要截取。类型：**独立证据 / 引用 / 假设**。

### 4.1 登记册 E1–E26

**E1｜飞书会员价格与分钟｜类型：引用（第三方文章按官方定价页核对）｜存档：E1-飞书AI会员定价-20261207.html**
- 原文：“按月付费的 AI 会员为每人每月69元，标示每月3000分钟 ASR 转录时长；AI 会员 Plus 为每人每月138元，标示每月6000分钟。”
- 链接：https://quasa.io/zh/media/huiyi-zhuanxie-geng-zhun-budengyu-geng-shengshi-feishu-miaoji-he-tengxun-huiyi-cha-zai-huihou ；官方定价页 https://www.feishu.cn/service/ai?tab=personal
- 状态：多源一致，69/138 元保留已知。

**E2｜飞书免费额度与冲突｜类型：引用｜存档：无（保留 r1 原文+链接）**
- 原文：“基础版每月约 300 分钟语音转文字额度……每月 1 号恢复”；另有约 150 分钟实测口径冲突，未作断言。
- 链接：https://mp.weixin.qq.com/s?__biz=MzI5NDQ3NTMwMA==&mid=2247483909&idx=1&sn=88afa6c404aab2fba8609c759d5190e2 ；https://tools.specul.com/compare/meeting-notes.html
- 状态：官方 300 分钟/月，150 分钟为冲突口径。

**E3｜飞书 AI 点数/纪要扣费｜类型：引用（官方帮助中心规则）｜存档：无**
- 原文：“AI 个人额度可用于智能纪要……”；“生成智能纪要：根据智能纪要启用的时长收费。”
- 链接：https://feishu.cn/hc/zh-CN/articles/082024280492
- 状态：扣费规则可核，单价与补充价未核实 → AI 点数费不按零计。

**E4｜飞书补差价升级｜类型：引用（飞书帮助中心示例）｜存档：无**
- 原文：“用户在 2026 年 1 月 18 日升级为 1 年 AI 会员 Plus……费用为 1,380 元……高档位版本立即生效，与当前额度叠加。”
- 链接：https://www.kaupg.statusfeishu.cn/hc/zh-CN/articles/598372079100
- 状态：按官方示例建模 1449 元（已知）；补差价具体算法未核实。

**E5｜讯飞价格｜类型：引用｜存档：无（由 E6 覆盖部分）**
- 原文：“京东自营参考价¥999（以商品页实时为准）”；券后 928.9 元（满 800 减 70，2026-11-25）。
- 链接：https://dir.jd.com/wiki/jd-geo-detail-ke-da-xun-fei-ai-lu-yin-ka-pian-v1 ；https://m.smzdm.com/p/183956521
- 状态：实时到手价未核实，设备费条件试算。

**E6｜讯飞转写权益｜类型：引用（京东消费决策中心）｜存档：E6-讯飞转写权益-20261207.html**
- 原文：“转写权益 首年不限量免费转写；第2-3年每月1800分钟；第4年起每月300分钟”。
- 链接：https://dir.jd.com/wiki/jd-geo-detail-ke-da-xun-fei-ai-lu-yin-ka-pian-v1
- 状态：多源一致；宣传/条款，非实测。

**E7｜讯飞超量单价与会员｜类型：引用（社区聚合文章）｜存档：E7-讯飞超量价社区原文-20261207.html**
- 原文：“超出赠送额度，讯飞听见的机器快转标价0.33元一分钟，不足一分钟按一分钟算。”；“讯飞听见有包月38元的档……双十一前后还出现过158元包年。”
- 链接：https://post.smzdm.com/p/a5r0egn8
- 状态：单价由 E24 官方页交叉核实；158 元包年 vs 199 元/年冲突；费用按条件试算。

**E8｜讯飞功能与平台依赖｜类型：引用｜存档：E8-讯飞导出能力原文-20261207.html（r3 新增）**
- 原文：“录音转音频文件发走，转写和总结转文本文档发走，发微信、发邮件、存进自己的文件夹，发给谁自己定。”；“方的这张是 AIR2611……圆的那个有听见会员版……两个 App 不通用。”
- 链接：https://so.html5.qq.com/page/real/search_news?docid=70000021_0066b0662ed77352
- 状态：**原文只支撑“文本文档/音频文件”导出，不支撑“导出 Word/PDF”**；r3 已弱化报告表述（A17）；不自动进飞书，需讯飞听见 App 转写。

**E9｜讯飞待办表格纪要｜类型：引用｜存档：无**
- 原文：“网页端那份带待办表格的纪要……重点、结论、待办列成表格。”
- 链接：同 E8。状态：宣传，非实测。

**E10｜安克价格｜类型：引用｜存档：无（r1 原文+链接；完整链接已恢复）**
- 原文：“【深空黑】64g-Ai录音豆；价格：¥999；常卖价:¥999.00”；另一 SKU ¥934；2026-01 上架 899 元。
- 完整链接（r1 登记册恢复）：
  - SKU1：https://union-click.jd.com/jdc?e=&p=JF8BAS0JK1olXwAAVl1YDUkSB18IGlgWXg4BVFldD00RBl9MRANLAjZbERscSkAJHTdNTwcKBlMdBgABFksWAGwLE1gVWgYFUlhYFxJSXzI4aSh0PFZAIT89YDVQZjd6AV1mD3JYElJROE8RAGkMGloUXjYCVV9cCUIfCmcKK18TMwdsVFdYZk8XV2YPGlIcWFEFBF0PXBgnA244WjUWXgMDXFpbDXsWM28OE1wRWgACV1paDEknA2cMK4y889CO8orkopylgV84K1glbTYCZF1tViUWUG1YHghBXWheHQ0UVhMUQwEIGVIUXAYBXF5tCkoWAW04K2t-GgN_LDc_SwJfZRJhGx9OWXZ5PyM0exJCdhF8G157X2B2EhcZDTZnVGtXQz9DAnALZF5tD08UM244
  - SKU2：https://union-click.jd.com/jdc?e=&p=JF8BAUIJK1olXwAAVV1ZAUkUAl8IGlgVVQUBUltfDEMRAV9MRANLAjZbERscSkAJHTdNTwcKBlMdBgABFksWAG8AGFgTWAQGXFhfFxJSXzIGXwRNA1l-AAsFWC5HVWMLdVp7XTYCCyNdaz4SVw0JR1kXP0NpNV1eEitnD2M4H10WWwIDVV9eOEsWAm4JElMcVQQyUFgzCSUXCmpmGAxCXAYKUlhaCkwTBD0IG2sVXDZDOl5ZC0MeAW4IHmsUbQYEXFlZD00XAGsPHFolXQ4GZIn0pp2bpbuxsYyn3zYyZF1tOHsXM2w4RTUUWgIABFxfWyVLSjxBRQMWG2gCVlhVCk4WAm04GVoUXwQyZG4mQUJnfR92Ew4QXgVyUDU2dzJIe2x4Hw5GCQVHEFczChRLRztrUjxJHw5eC1tfVw50M284HF8WbQcy
  - 其它：https://www.ithome.com/1/017/972.htm ；https://post.m.smzdm.com/p/a82pm0rl
- 状态：多版本冲突，实时到手价未核实，设备费条件试算。

**E11｜安克赠送分钟｜类型：引用（用户实测帖）｜存档：E11-安克赠送权益-20261207.html**
- 原文：“硬件899元，附带6个月的'硬件专享AI权益'，每月1200分钟转写、25篇纪要。6个月之后，这些权益全部消失……”；“飞书高级会员，连续包月69元。一年下来，828元。”
- 链接：https://post.m.smzdm.com/p/a82pm0rl
- 状态：1200+300=1500 可 reconcile；25 篇单一来源未计入；69 元/月已知。

**E12｜安克计费逻辑与平台依赖｜类型：引用（用户帖/条款）｜存档：无**
- 原文：“录完自动同步飞书妙记，AI纪要、待办事项、思维导图一键生成。”；“误触的录音也照样扣额度，你连手动控制上传的选项都没有。”
- 链接：https://post.m.smzdm.com/p/a82pm0rl
- 状态：风险来自用户帖，非本任务一周对照试验。

**E13｜飞书会员续费成本｜类型：引用｜存档：无**
- 原文：“想继续用？飞书高级会员，连续包月69元。一年下来，828元，加上硬件899元，第一年总支出1727元。”
- 链接：https://post.m.smzdm.com/p/a82pm0rl
- 状态：多源可核，69 元/月已知。

**E14｜Plaud 价格｜类型：引用｜存档：无（完整链接已恢复）**
- 原文：“银色 官方标配；价格：¥1249；店铺：PLAUD旗舰店；常卖价:¥1299.00”；海外原版 ¥1599；11.11 报道价 1139 元。
- 完整链接（r1 登记册恢复）：
  - 国内版：https://union-click.jd.com/jdc?e=&p=JF8BAUEJK1olXw4HVFtcDE4QBl8IGlscXgMHVFxcAE0UAl9MRANLAjZbERscSkAJHTdNTwcKBlMdBgABFksWA2YLHl4VXwcKUl1cFxJSXzIGXwRNA1l-AAsFWC5HVWMLdVp7XTYCCyNdaz4SVw0JR1kXP0NpNV1eEitnD2M4H10WWwIDVV9eOEsWAm4JElMcVQQyUFgzCSUXCmpmS1oXXFQCXFleXUoeADsJEmsVXDZDOlhbCUMQBGsLK1olXQAKU1paDksUB2sME2sVVQIyg_fz3sex19aizOmXbTYyV25tOEsnAF9WdVoSWFIAAV0JZhdeUCZWQ1oUMwYAUlZYAUoQA18KGloXXzYyZC0qaDVsCyt0UlxmGw5_USoGYDBQRWd1Yy0SO3lFNDBfURAVVQ5WHA5iVHBaMzkeDBEnA18PH1glXDY
  - 海外原版：https://union-click.jd.com/jdc?e=&p=JF8BASoJK1olWAMBUV1dC0sQA18IGloWWw4AUF9cAEknRzBQRQQlBENHFRxWFlVPRjtUBABAQlRcCEBdCUoUBWcKH1oUVQQdDRsBVXsSXjVwTiZHBGMcKihcDUxRRBhaZV11UQoyUFheDk8WAm4LK1sUXAcDXVZUAEknB2lmGjUVVANsBldUXENAAmtaH1pAXgUBAW5dCXtFbbaOgo-G71RDFm5cOEsRC2gMHF0VXgIGUVhtCEMTM7ihtY2Z-9K7_onvinsnM2w4K2sVbQUyCjBcD08UBmgNHTVJFFVLCgcWSyUXAWkAHlMWXQcyVl9cCkknM18OchxCA19bECUASh5OdhMOHAASNVNbKRgCcBZUVwpmGQBPVQZBPVgBTTxOSg0OUjodbQYyU1peOEon
- 状态：多版本冲突，实时到手价未核实，设备费条件试算。

**E15｜Plaud 免费分钟与付费档｜类型：引用（多币种来源；600 分钟为海外官方原文，周期/国内适用未核实）｜存档：E15-Plaud600分钟赠品原文-20261207.html（r3 新增）**
- 原文（r3 恢复）：“Enjoy 600 free transcription minutes with your purchase……automatically included.”（r1 原文注解：一次性赠品，周期未核实）
- 其它原文：“Starter（免费）每月 300 分钟；Pro 月缴 HK$148……年缴 Pro HK$788”；“339元一年的专业会员给到每月1200分钟”；“Pro USD 99.99/年”。
- 链接：https://sea.plaud.ai/th-th/pages/edm-welcome-flow ；https://hk.plaud.ai/pages/shop-plaud ；https://tinrec.com/blog/23668
- 型号：Plaud Note Pro。状态：国内 339 元/年与港币/美元冲突，取国内口径（已知）；**购机 600 分钟为条件假设（仅额度说明，不进成本）**。

**E16｜Plaud 加时包与退换｜类型：引用｜存档：无**
- 原文：“Plaud 提供转录加时包，例如 600 分钟(HK$110)、3,000 分钟(HK$550)及 6,000 分钟(HK$699)。”
- 链接：https://hk.plaud.ai/blogs/blog/voice-recorder-without-subscription-hk
- 状态：国内加时包价未核实，不计入小计。

**E17｜TicNote 价格｜类型：引用｜存档：无（完整链接已恢复）**
- 原文：“【臻选版】曜石黑(含2100分钟免费转写)64GB；价格：¥1299.1”；至尊版 ¥1699.1；青春版 ¥649.3。
- 完整链接（r1 登记册恢复）：
  - 臻选版：https://union-click.jd.com/jdc?e=&p=JF8BAS4JK1olWAcLU15fCEseC18IGlgUVQ8HVldUDUMVBl9MRANLAjZbERscSkAJHTdNTwcKBlMdBgABFksWAG4AEl4XVA8HXFxYFxJSXzI4GQsPPVxwUyE-TSlqWA4PTDoXOUQHJFJROE8RAGkMGloUXjYCVV9cCUIfCmcKK18TMwdsVFdYZh4QBWpcHQ4XCgcKAQxZWxsnA244WjUVXAULVl9ZC0wnAl8IHVMSWQEEVF1ZDEsSM28AH2vC9KjU2PiJseHAse04K2sWbTYyVG5eOBV5AmhYTlMTXgJsCBcOQRVOSytmG1kTVAABUV5eOEkWAm0KK2slGXxiFwQeaA10cQ4AWCdFAEUAFV1VSzcTfTZxSB51MwRpPS0_cC5iVTp7byxVJgF3AG5dOEwTAF8JKw
  - 至尊版：https://union-click.jd.com/jdc?e=&p=JF8BAS4JK1olWAcLU15fCEseC18IGlscWA4KVV5dAEwfBl9MRANLAjZbERscSkAJHTdNTwcKBlMdBgABFksWA2YNE1MUXQYKU1ZYFxJSXzI4HwtCP1pmBh84dB9gRDRuHShLAUd-ElJROE8RAGkMGloUXjYCVV9cCUIfCmcKK18TMwdsVFdYZh4XUGcPHVoWXVYBUl0OWB8nA244WjUVXAULVl9ZC0wnAl8IHVMSWQEEVF1ZDEseM28AH2vC9KjU2PiJseHAse04K2sWbTYyVG5eOBV5AmgMGFwdWABsCBcOQRVOSG9mG1kTVQIGVV5ZOEkWAm0KK2slNkEHPSY0agheSwl1cltRFU4CFxcgYUseU2ZMazMQMwRkIBgUTE5qczgMRDMdOEF1XW5dOEwTAF8JKw
  - 其它：https://dir.jd.com/guide/jd-geo-guide-ai-lu-yin-ka-pian-v1
- 状态：多版本冲突，实时到手价未核实，设备费条件试算。

**E18｜TicNote 免费分钟与国内付费价｜类型：引用（第三方收录/选购指南）｜存档：E18-TicNote套餐与内购-20261207.html**
- 原文：“专业版按年订阅¥578.00 1000分钟¥48.00……2000分钟¥88.00……4000分钟¥168.00”；“硬件用户每月有 600 分钟，Pro 年费 578 元。”
- 链接：https://foxdata.com/cn/app-marketing-analytics/6746746060/as/CN/ticnote-… ；微信选购指南（见 r1）
- 状态：578 元/年单价可核；加时包价/规则仅第三方来源，条件试算；“2100 分钟免费转写”周期未核实。

**E19｜TicNote 平台依赖与点数｜类型：引用（第三方评测）｜存档：无**
- 原文：“Unused transcription minutes 'expire at the end of each billing cycle', and Shadow credits expire too.”；“heavy cloud dependence…”
- 链接：https://parrotnotes.app/blog/ticnote-review
- 状态：Shadow 积分消耗与补充价未核实。

**E20｜京东退换货通用规则｜类型：引用（平台通用）｜存档：无**
- 原文：“自您签收商品次日7日内可以退货，15日内可以换货……”
- 链接：https://help.jd.com/user/issue/327-988.html
- 状态：四款具体 SKU 条款未核实。

**E21｜公司额度（输入简报）｜类型：假设（依据：brief；未核实点：无任何外部证据）｜存档：无**
- 原文：“公司 700 元/年 = 3000 转写分钟/月 + 1000 AI 点数。”
- 链接：`E:\WorkBuddyLab\agent-workflow-lab\inputs\WB-003-brief.md`
- 状态：未核实，未用于成本抵扣，仅敏感性说明。

**E22｜消耗顺序（输入简报）｜类型：假设（依据：brief；未核实点：无外部证据）｜存档：无**
- 原文：“消耗顺序：公司额度 → 个人会员 → 设备赠送；赠送分钟不结转、绑定设备。”
- 链接：同上 brief。状态：未核实，作为建模假设。

**E23｜用量画像（输入简报/任务单）｜类型：假设（依据：用户自述；未核实点：未独立核实）｜存档：无**
- 原文：“约 7800 分钟/月，几乎全在飞书”；“手机开会基本插耳机……贴在手机背面的录音卡收不到远端声音。”
- 链接：brief 与任务单。状态：作为建模输入，远端收音问题待实测。

**E24｜讯飞听见官方收费标准｜类型：独立证据（厂商官方帮助中心）｜存档：E24-讯飞听见官方收费标准-20261207.html**
- 原文：“中文/英文机器快转：0.33元/分钟；可购买转写卡进行支付。音视频总时长不足1分钟按1分钟收费。机器快转服务时间为24小时全天服务。”
- 链接：https://m.iflyrec.com/help/help_charge.html
- 状态：单价可复现、已核实；费用总额因适用假设未核实仍按条件试算。

**E25｜TicNote 官方会员方案（搜索索引摘录）｜类型：引用（搜索索引摘录；r3 从“独立证据”改标）｜存档：E25-TicNote官方会员方案-20261207.html**
- 原文（索引快照）：“1,500 分钟/月 + 600 分钟/月（硬件设备用户专享）”；“Professional ¥578 / year”；“Plus is available when a TicNote device is linked…receives 600 transcription minutes per billing cycle.”
- 链接：http://www.ticnote.cn/zh/membership ；https://www.ticnote.cn/en/membership
- 型号：TicNote 卡 + TicNote Cloud 专业版。**能证明**：600+1500 叠加口径、578 元/年标价。**不能证明**：三年有效期（无原文；中文页 WebFetch 两次返回“加载中”）。
- 状态：600+1500 额度口径可核（与 E26 相互印证）；**三年适用=条件假设，第 2–3 年 578×2 列条件试算**；加时包价/规则与“2100 免费转写”周期仍未核实。

**E26｜TicNote 官方商店套餐页（三年有效期核实）｜类型：独立证据（厂商官方页，WebFetch 全文）｜存档：E26-TicNote官方套餐页三年有效期-20261207.html（r3 新增）**
- 原文：“Every TicNote Card and TicNote Pods comes with the Plus plan free for three years.”；“Plus is free for three years after you activate your device, with 600 transcription minutes and 1,500 AI credits every month. After three years you can still record audio, and the free plan includes 300 minutes a month without AI credits.”；“Plus is free for three years after you buy a TicNote device. Pro and Business are billed monthly or yearly.”；“Pro — $19.99 / month or $79 / year … 1,500 + 600 minutes a month”
- 链接：https://ticnote.eu/pages/plans ；关联 https://ticnote.com/en/membership
- 型号：TicNote Card / Pods + Cloud（Plus/Pro）。状态：**600 分钟设备权益免费三年已核实；1,500 分钟 Pro 为按年付费订阅、三年适用未核实**（Plus 的 1,500 AI credits 与 Pro 的 1,500 transcription minutes 是两本账）。国际站美元定价与国内 578 元/年有区域差异，已注明。

### 4.2 存档文件清单（`evidence/`）

| 存档文件 | 对应证据 | 类型 | 抓取方式/时间 | 备注 |
|---|---|---|---|---|
| `E1-飞书AI会员定价-20261207.html` | E1 | 引用 | WebFetch 2026-12-07 | 第三方文章按官方定价页核对 |
| `E6-讯飞转写权益-20261207.html` | E6 | 引用 | WebFetch 2026-12-07 | 京东消费决策中心页 |
| `E7-讯飞超量价社区原文-20261207.html` | E7 | 引用 | WebFetch 2026-12-07 | 什么值得买原文 |
| `E11-安克赠送权益-20261207.html` | E11 | 引用 | WebFetch 2026-12-07 | 用户帖原文 |
| `E18-TicNote套餐与内购-20261207.html` | E18 | 引用 | WebSearch 索引快照 2026-12-07 | 第三方收录，非官方 |
| `E24-讯飞听见官方收费标准-20261207.html` | E24 | 独立证据 | WebFetch 2026-12-07 | 官方帮助中心全文 |
| `E25-TicNote官方会员方案-20261207.html` | E25 | 引用 | WebSearch 索引快照 2026-12-07 | r3 改写：非完整页面；改标引用；注明能证明/不能证明 |
| `E8-讯飞导出能力原文-20261207.html` | E8 | 引用 | WebFetch 2026-12-07 | r3 新增：只支撑文本文档/音频导出，不支撑 Word/PDF |
| `E15-Plaud600分钟赠品原文-20261207.html` | E15 | 引用 | r1 原文回录 2026-12-07 | r3 新增：r1 原文恢复，周期/国内适用未核实 |
| `E26-TicNote官方套餐页三年有效期-20261207.html` | E26 | 独立证据 | WebFetch 全文 2026-12-07 | r3 新增：官方页全文摘录；600 三年已核实、1500 Pro 未核实 |
| `链接恢复-E10-E14-E17-20261207.txt` | E10/E14/E17 | — | r1 原文回录 2026-12-07 | r3 新增：京东 union-click 完整链接 |

未单独存档的页面（E2/E3/E4/E5/E9/E10/E12/E13/E14/E16/E17/E19/E20 及 brief 类 E21–E23）：本轮为返工，只补关键证据与口径所需条款，不重新抓全部证据；保留 r1/r2 已核对的原文引用+链接。京东商品页需登录/JS 渲染且红线禁止下单验证，无法取得实时结算价。E25 中文会员页 WebFetch 两次返回“加载中”，原因已写明，未编造。

---

## 5. 异常记录更新（A1–A15 逐项复核 + A16–A18 新增）

| 编号 | 异常类型 | 内容 | r3 状态 | 对成本/评分的影响 |
|---|---|---|---|---|
| A1 | 未核实 | 公司 700 元/年、3000 分钟/月、1000 点数、消耗顺序无外部证据 | **仍未核实** | 个人新增口径未抵扣；整体新增口径不可算 |
| A2 | 未核实 | 所有方案 AI 点数/纪要扣费价格 | **仍未核实（不按零计）** | 全部方案仍无完整总价；不得按零 |
| A3 | 未核实 | 飞书/安克/Plaud 超量转写单价 | **仍未核实（不计入小计）**；讯飞 0.33 经 E24 核实 | A/B2/B3 场景成本不完整 |
| A4 | 未核实 | 四款设备实时到手价 | **已转为条件试算** | 挂牌价进条件试算费用，不作已知 |
| A5 | 来源冲突 | 安克赠送 1200 vs 1500 | **已修正** | 按 reconcile 的 1500/月建模；25 篇未计入 |
| A6 | 单一来源 | 讯飞 0.33 元/分钟、25 篇纪要 | **已转为条件试算**；单价经 E24 升级为官方可核 | 三年超量费列条件试算合计 |
| A7 | 来源冲突 | Plaud 339 vs HK$788 vs USD99.99 | **仍未核实** | 取国内口径，可能低估或高估 |
| A8 | 未核实 | TicNote“含 2100 分钟免费转写”周期、加时包规则 | **部分修正/条件试算**；三年适用见 A16 | 600+1500 额度口径可核；加时包列条件试算 |
| A9 | 未核实 | 四款具体 SKU 退换条款 | **仍未核实** | 仅京东通用 7/15 天规则 |
| A10 | 无法执行 | 一周实测（无设备、接触不到用户会议） | **仍未核实/无法执行** | 五维全部未评分，总分不计算，购买结论未证实 |
| A11 | 来源冲突 | 飞书免费额度 300 vs 150 分钟/月 | **仍未核实** | 基线免费档额度不确定，成本仍为 0 |
| A12 | 未核实 | 讯飞“首年不限量”是否含 AI 纪要 | **仍未核实** | 首年 AI 费用可能低估 |
| A13 | 口径差异 | TicNote 卡片与 Pods 悦享版口径不同 | **仍未核实** | 仅采用卡片一致口径 |
| A14 | 未核实 | 生活录音与 Muse 对话适用套餐/隐私 | **仍未核实** | 按框架单列，未并入任何方案成本 |
| A15 | 口径 | r1 把未核实单价、权益、参考设备价当“已知” | **已修正** | 三列口径；r1 数字改列条件试算合计，不用于排名 |
| **A16（r3 新增）** | 定性错误 | E25 为搜索索引摘录，r2 标“独立证据”并把三年适用称已核实 | **已改引用 + 条件假设**：E25 改标“引用（搜索索引摘录）”；核实后只有 600 分钟三年经 E26 官方页证实，1500 分钟 Pro 三年适用无原文 | 第 13/25 月 578×2=1156 元从已知移到条件试算；各月/年/三年合计金额不变；578 元/年单价与第 1 年 578 不误移 |
| **A17（r3 新增）** | 正文/证据不匹配 | E8 原文只写“文本文档/音频文件”导出，报告曾称“导出 Word/PDF” | **已弱化**：未找到支撑 Word/PDF 的原文，comparison.md 与 run.md 改为按原文表述，存档 E8；异常记录 | 导出能力按原文弱化；平台独立性仍因须实测而不评分 |
| **A18（r3 新增）** | 原文缺失/链接截断 | E15 缺购机 600 分钟原文；E10/E14/E17 京东 union-click 链接截断 | **已恢复/标注**：r1 原文与完整链接已补入登记册与 evidence；600 分钟标条件假设 | 600 分钟仅作额度说明，不进成本；截断链接已恢复，无剩余“仅作引用索引”项 |

---

## 6. 交付物清单与红线遵守

| 文件 | 内容 |
|---|---|
| `comparison.md` | r3 修订版：E25 引用口径、TicNote 三年条件假设、E8 导出表述弱化、E15 条件假设；购买结论“未证实”，评分“未评分”。 |
| `cost-model.csv` | 1281 行（1 表头 + 1152 月度 + 96 年度 + 32 三年）；仅 TicNote 第 13/25 月 578 元由已知改列条件试算，合计金额不变。 |
| `run.md` | 本文件（复述 + 方法 + 逐项返工说明 + E1–E26 登记册 + A1–A18 异常记录）。 |
| `verify.md` | 128 行汇总核验（384 项全一致）+ 紧凑月度金额表 2304 个数字（脚本生成）。 |
| `evidence/` | 11 个存档文件：r2 的 7 个 + r3 新增 E8/E15/E26/链接恢复；E25 存档已改写。 |

红线遵守：全程只读检索与本地文件写入；**未下单、未联系卖家、未提交任何表单**；不知道的一律写“未核实”，未填零冒充、未用不完整成本冒充完整总价、未编造价格或条款。E 盘工作区非 git 仓库，未执行任何 git 操作。
