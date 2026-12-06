# WB-003 执行说明

## 0. 开工前复述（任务单要求：先复述，再开工）

### 0.1 输入是什么

开工前读取了三个文件，均为只读，未改动：

1. `E:\WorkBuddyLab\agent-workflow-lab\tasks\WB-003.md` —— 任务单/执行指令。
2. `E:\WorkBuddyLab\agent-workflow-lab\inputs\WB-003-brief.md` —— 输入简报（用户画像、真正的 why、候选设备已知价格/要点、飞书档位）。简报自己也声明"均待执行层重新核实"，其中价格、分钟数、赠送顺序、设备参数只能当待核实输入，不能直接用于最终计算。
3. `E:\WorkBuddyLab\agent-workflow-lab\inputs\WB-003-framework.md` —— 比较框架（Codex 规划，2026-12-06，session 01a24bb6-940e-7ed0-800c-676f7e6f3802）。任务单明确"框架为准；框架与任务单冲突时以框架为准，并在 run.md 里注明"。

用户真实需求（brief 第 12 行 + 框架第 1 节）：交付物是"待办/任务清单（谁让我干什么、截止哪天）"，录音是原材料、全文转写是中间品，不是最终目的。决策门槛是"先证伪，后购买"。

### 0.2 要算什么

1. **抓证据**：按框架第 3 节，到京东/淘宝商品页（及其关联官方服务条款）抓四款设备——科大讯飞 AI 录音卡 AIR2611、安克 AI 录音豆、Plaud Note Pro、TicNote——的：实时价格（标价、到手价、券/会员/补贴/运费/适用时间）、赠送分钟（数量、周期、起止、领取条件、有效期、叠加规则、适用功能）、超量单价（含 AI 点数补充费）、第 2–3 年条款、退换条款、功能与平台依赖（远端收音、导出、任务提取）。每条证据保留原文、来源链接、店铺/页面名、抓取时间、适用型号、截图或页面存档。找不到、表述不清或来源冲突的字段写"未核实"并记录原因；**不许推测、不许编造价格和条款**；背景里给的价格和分钟数也要重新核实后再用。
2. **建成本模型**：按框架第 1 节逐月计算 36 个月。场景 A 全量 7800 分钟/月、B1 25%（1950）、B2 50%（3900）、B3 75%（5850）。输出第 1/2/3 年分项和三年汇总。分钟与 AI 点数分开记账；公司额度、个人会员、设备赠送分开记录，按已核实消耗顺序算、不重复计入；个人新增支出与整体新增支出分开列；设"不购设备的飞书现有方案"为基线，比较 69 元/月、Plus 138 元/月、补差价升级等会员组合；未知必要费用使总价算不全时，展示"已知费用小计＋未核实项目"，不填完整总价。
3. **打分**：按框架第 2 节，待办/任务提取 40%、远端收音 25%、平台独立性 15%、形态 10%、识别准确率 10%，每项 0–5 分，加权满分 100，成本单列不纳入能力分。**一周实测我无法执行**（手头没有设备，也接触不到用户的会议），实测依赖的分数记"未评分"并写明原因，不凭商品宣传页打分；每项分数保存证据和扣分原因；不完整的总分不与完整总分直接排名。
4. **证伪结论**：按框架第 4 节写结论状态。没有一周实测证据，购买结论统一写"未证实"，不输出购买推荐；同时写明什么样的实测结果能改变结论。

### 0.3 交付物是哪三个文件

全部写到 `E:\WorkBuddyLab\agent-workflow-lab\results\WB-003\r1\`（E 盘工作区非 git 仓库，只写本地文件，不提交 git）：

| 文件 | 内容 |
|---|---|
| `comparison.md` | 对比报告。方案为列、指标为行（行结构见框架第 5 节），含证据原文与链接、证伪结论。 |
| `cost-model.csv` | 可复算成本表。每行一个（方案 × 场景 × 月份），列出输入分钟、额度、超量分钟、会员费、超量费、AI 点数费、设备费、当月合计；另附年度汇总行和三年汇总行。金额以元为单位，保留 2 位小数；分钟取整方式在 run.md 注明。 |
| `run.md` | 方法、逐项说明、异常记录（未核实项、来源冲突、无法复现项及其对成本或评分的影响）。 |

### 0.4 写到哪个目录

`E:\WorkBuddyLab\agent-workflow-lab\results\WB-003\r1\`（已存在，空目录）。

### 0.5 什么情况下结论写"未证实"

- **总原则**：没有一周实测证据，购买结论统一写"未证实"，不输出购买推荐（任务单第 8/20 行、框架第 4 节第 78 行）。本任务中一周实测无法执行（无设备、接触不到用户会议），因此购买结论必然为"未证实"。
- 框架第 4 节列出的"购买必要性未获证实"触发条件：
  1. 线上会占绝大多数，飞书云端纪要＋待办提取已能覆盖任务，人工核对负担可接受，且额度方案可满足用量；
  2. 新设备不能稳定采集远端发言，或对任务、责任人、截止日期的遗漏与错误没有实际改善；
  3. 设备虽能生成全文，但提取和核对任务所需时间没有足够改善，无法解决每天确认工作任务的问题；
  4. 设备的必要费用、平台依赖、退换或服务条款无法核实，导致三年成本或实际可用性无法判断。
- 一句话口径（框架第 106 行）：一周实测证明设备相对现有方案能可靠改善任务清单、且必要费用与条款可核实时，才进入"可以买"的判断；证据不足、必要性被证伪或关键费用未核实时，结论为"暂不买"。

### 0.6 红线（全程遵守）

不下单、不联系卖家、不提交任何表单；不知道的写"未核实"，不许填零冒充、不许用不完整成本冒充完整总价、不许编造价格和条款。

---

## 1. 执行方法与范围

1. 读取三个输入文件（任务单、简报、框架），按任务单"复述确认关"先把第 0 节写入本文件，再开始检索。
2. 证据采集：`WebSearch`（2026-12-06）检索京东/淘宝商品页、京东消费决策中心页、厂商官方页/帮助中心、带日期的媒体与社区帖；对信息量大的页面用 `WebFetch` 取全文并逐字摘录关键句。
3. **未取得实时结算价**：商品页需登录/JS 渲染，且红线禁止下单/联系卖家/提交表单，故凡需结算才能确认的价格一律标"未核实（实时到手价）"；采用搜索索引快照中的标价/参考价与带日期促销价建模，并保留原文与日期。
4. 逐月建模：8 个方案 × 4 个场景 × 36 个月 = 1152 个月度行，另加 96 个年度汇总行与 32 个三年汇总行，共 1280 数据行 + 1 表头 = 1281 行。生成脚本放在 `C:\Users\TUF\.codebuddy\projects\wsl.localhost-Ubuntu-root\wb-003-r1\gen_cost_model.py`（工作区外，非交付物），便于复算。
5. 打分：按框架第 2 节权重整理评分表；因无法一周实测，全部记"未评分"、总分不计算（详见 comparison.md 第三节）。
6. 结论：按框架第 4 节写"未证实"，不输出购买推荐。
7. 全程只读检索，未下单、未联系卖家、未提交任何表单；E 盘工作区非 git 仓库，只写本地文件，未提交 git。

**框架与任务单冲突**：执行中未发现二者冲突。任务单明确"框架为准"，若后续发现冲突应以框架为准并在本节注明。

---

## 2. 成本模型口径、假设与取整方式

- **口径**：`cost-model.csv` 全部为**个人新增支出口径**。公司额度按未核实处理，表中"公司额度分钟"列一律为 `0(未核实不抵扣)`。整体新增支出口径（若公司另购额度）因输入未核实，未计入，仅在 comparison.md 作敏感性说明。
- **场景**：A=7800、B1=1950、B2=3900、B3=5850 分钟/月；实测 B 场景（p）首月后才能确定，本轮无实测，不计算。
- **额度顺序**：brief 给出"公司额度 → 个人会员 → 设备赠送；赠送分钟不结转、绑定设备"。该顺序**无外部证据**，标未核实；因公司额度按 0 计，实际生效顺序为"个人会员 → 设备赠送"，作为**建模假设**使用并在每行"未核实项目"列标注。
- **分钟取整**：
  - 讯飞超量有原文"不足一分钟按一分钟算"（E3），按整数分钟向上取整；本模型输入分钟本身为整数，故超量分钟为整数。
  - TicNote 加时包为整包（1000/2000/4000 分钟），不足 1000 分钟按 1000 分钟包计，并用动态规划取最优整包组合（如 5700 分钟→4000+2000 包=168+88=256 元，优于 4000+1000+1000=264 元与 6×1000=288 元）。
  - 其他方案的超量计费取整规则未核实，统一按整数分钟记录，不虚构单价。
- **金额**：一律元，保留 2 位小数，Decimal 精确运算，四舍五入 ROUND_HALF_UP。
- **AI 点数费**：所有方案均未核实，**不按零计**，CSV 中该列写"未核实"，总价列写"已知费用小计（非完整总价）"。
- **设备费**：讯飞 999、安克 999、Plaud 1249、TicNote 1299.10 元，均取搜索索引快照的挂牌/参考价；均非实时到手价。
- **会员费**：
  - 飞书 69 元/月、Plus 138 元/月（多源可核）；69 元/年口径 699 元/年（aistacknav）。
  - 补差价升级：按飞书帮助中心升级示例，首月付 1380 元（1 年 Plus）+ 原 69 元首月=1449 元，Plus 额度 6000 分钟/月按 12 个月计，第 13 月起回 300 分钟/月；示例原文见 E12。**"补差价"具体金额与生效规则未核实**，此为按官方示例的假设。
  - 安克：第 7–36 月按 69 元/月购入飞书 AI 会员（3000 分钟/月）；第 1–6 月用免费 300 + 赠送 1200。
  - Plaud：国内 Pro 年费 339 元，第 1/13/25 月各付一次，共 1017 元；与港币/美元价冲突另记。
  - TicNote：国内专业版年费 578 元，第 1/13/25 月各付一次，共 1734 元；设备 600 + Pro 1500 = 2100 分钟/月。
- **超量费**：
  - 讯飞：第 1–12 月不限量=0；第 13–36 月按 `(输入-1800)×0.33` 元。
  - TicNote：按最优整包。
  - 飞书全档、安克、Plaud：超量单价未核实，CSV 中写"未核实"，不计入已知小计。
- **生活录音与 Muse 对话**：按框架第 1.1 节先单列为参数；未确认其转写/摘要/隐私处理适用哪个套餐，故**未并入任何方案成本**。
- **未核实项目的展示**：每行"未核实项目"列逐项列出；"已知费用小计元"只含已核实费用，不冒充完整总价。

---

## 3. 逐项说明（对应任务单 4 项）

1. **抓证据**：完成 24 条证据登记（见第 4 节），覆盖四款设备的价格、赠送分钟、超量单价、第 2–3 年条款、退换条款、功能与平台依赖，以及飞书档位与点数规则。背景中的价格与分钟数已重新检索：讯飞 999→多源参考价 999/998.9/928.9；安克 899→京东挂牌 999（另 934/899）；Plaud 1299→京东旗舰店 1249（另 1139/1599）；TicNote 999→京东臻选 1299.1（另 649.3/1699.1）；飞书 69/138/3000/6000 多源可核，公司 700 元/年未核实。冲突项分别记录，未自行择一断言。
2. **成本模型**：`cost-model.csv` 已生成，结构见第 2 节与 comparison.md 第二节。
3. **打分**：按框架第 2 节权重整理，5 维度全部"未评分"，总分不计算，见 comparison.md 第三节；每项未评分原因已写明。
4. **证伪结论**：购买结论"未证实"，写明改变结论所需的实测证据组合，见 comparison.md 第四节。

---

## 4. 证据登记册（原文 / 来源链接 / 店铺页面 / 抓取时间 / 适用型号 / 状态）

抓取时间均为 **2026-12-06**（带日期的历史帖按帖中日期注明）。以下"原文"为逐字摘录或紧邻上下文的最小必要截取。

### 4.1 飞书基线与档位

**E1｜飞书会员价格与分钟｜可核（多源一致）**
- 原文（quasa.io，核对 2026-11-19）："按月付费的 AI 会员为每人每月 69 元，标示每月 3000 分钟 ASR 转录时长；AI 会员 Plus 为每人每月 138 元，标示每月 6000 分钟。"
- 原文（飞书公众号，核对 2026-10-14）："AI会员69元/月138元/月起……ASR语音转文字3000分钟/月6000分钟/月"。
- 原文（aistacknav，核对 2026-10-31）："Lark AI Premium Member (Individual) Continuous monthly subscription ¥69; Continuous annual subscription ¥699"。
- 链接：https://quasa.io/zh/media/huiyi-zhuanxie-geng-zhun-budengyu-geng-shengshi-feishu-miaoji-he-tengxun-huiyi-cha-zai-huihou ；https://mp.weixin.qq.com/s?__biz=MzcwNDM3NzgwNw==&mid=2247483823&idx=1&sn=50040892c70127847cefb00065f1dcdf&chksm=f5b7f31354bbaa802fef0e838e42fb3f33f741173844958531a71f2bf0a9eabd60e17e5f0774#rd ；https://en.aistacknav.com/tool/feishu-minutes/
- 页面：QUASA / 林的商业笔记（引飞书官网版本对比页）/ AI Stack Nav；型号：飞书个人 AI 会员、AI 会员 Plus。

**E2｜飞书免费额度与冲突｜部分冲突**
- 原文（微信教程，核对 2026-11-27）："基础版每月约 300 分钟语音转文字额度……每月 1 号恢复"；"免费额度另有约 150 分钟实测口径——什么值得买 2026-11 月，与官方口径冲突，正文写为'以自己账号为准'，未作断言。"
- 原文（specul.com）："体验版 ¥0：AI 纪要 2 篇/人、妙记 300 分钟/月"。
- 链接：https://mp.weixin.qq.com/s?__biz=MzI5NDQ3NTMwMA==&mid=2247483909&idx=1&sn=88afa6c404aab2fba8609c759d5190e2&chksm=ed3cb4dbe2e8ede448cdea61d8046c34ae2d0212be9a053be3d879971b45ba1d2631ce59f446#rd ；https://tools.specul.com/compare/meeting-notes.html
- 型号：飞书妙记免费版。状态：官方口径 300 分钟/月，150 分钟为冲突口径，记录未断言。

**E3｜飞书 AI 点数/纪要扣费｜规则可核、单价未核实**
- 原文（飞书帮助中心）："AI 个人额度可用于智能纪要、知识问答、妙搭、多维表格官方字段捷径。"；"生成智能纪要：根据智能纪要启用的时长收费。"；"AI 会员 Plus：提供多种档位的 AI 个人额度（飞书 AI 会员的 2 倍—40 倍）"。
- 原文（飞书文档周刊）："69元/月仅50篇额度、3000分钟时长"。
- 链接：https://feishu.cn/hc/zh-CN/articles/082024280492 ；https://feishu.cn/docx/Ae7QdCJPworRUFxXy3ocnziInVe
- 型号：飞书 AI 会员/Plus。状态：扣费规则可核，**每篇/每小时扣多少点数与补充价格未核实 → AI 点数费不按零计**。

**E4｜飞书补差价升级｜规则部分可核、补差价金额未核实**
- 原文（飞书帮助中心升级说明）："用户在 2026 年 1 月 18 日升级为 1 年 AI 会员 Plus（2,000 点/月档位），费用为 1,380 元。升级时，需立即支付 1 年的 AI 会员 Plus 费用 1,380 元。"；"高档位版本立即生效，与当前额度叠加。"；"原连续包月服务在 2026 年 1 月 1 日~2026 年 1 月 31 日期间依然有效，到期后不再自动续费。"
- 链接：https://www.kaupg.statusfeishu.cn/hc/zh-CN/articles/598372079100
- 型号：飞书 AI 会员升级 Plus。状态：按官方示例建模，补差价具体算法未核实。

### 4.2 科大讯飞 AIR2611

**E5｜价格｜参考价可核，实时到手价未核实**
- 原文（京东消费决策中心）："京东自营参考价¥999（以商品页实时为准）"；选购页"AIR2611(深空灰) ¥998.9 / AIR2611(曜石黑) ¥999 / AIR2611(3年保修) ¥999"，并注明"价格为京东平台参考区间，非实时报价，以下单页为准"。
- 原文（什么值得买）："京东此款目前活动售价998.9元，下单1件，实付低至998.9元"。
- 原文（什么值得买聚合页，2026-11-25）："讯飞AI录音卡 928.9元(需用券) 京东该商品正在促销，领取满800减70元优惠券，最终到手价928.9元/件"。
- 链接：https://dir.jd.com/wiki/jd-geo-detail-ke-da-xun-fei-ai-lu-yin-ka-pian-v1 ；https://dir.jd.com/guide/jd-geo-guide-ke-da-xun-fei-ai-lu-yin-ka-v1 ；https://m.smzdm.com/p/183956521 ；https://www.smzdm.com/sou/8184
- 页面：京东消费决策中心 / 什么值得买；型号：AIR2611（深空灰/曜石黑）。状态：实时到手价未核实。

**E6｜转写权益｜多源一致**
- 原文（微信公众号 AI硬件观察局，2026-11-25）："讯飞是首年转写转译不限量，第二年第三年每月 1800 分钟，第四年起每月 300 分钟，另给 3 年 10GB 云空间和不限期的 1GB。"
- 原文（京东消费决策中心）："转写权益 首年不限量免费转写；第2-3年每月1800分钟；第4年起每月300分钟"。
- 原文（什么值得买）："第一年不限量，第二、三年每月1800分钟，第四年起，每月300分钟……额度按月给，用不完不累积。"
- 链接：https://mp.weixin.qq.com/s?__biz=MzY5ODA3MjY5OQ==&mid=2247484886&idx=1&sn=92f7898aa4a1c4c4f3517c305331619e&chksm=f5951816a253e673b195817d3e3063732728f8424d04d6261b8c3b1b11790b118e93d2621281#rd ；https://dir.jd.com/wiki/jd-geo-detail-ke-da-xun-fei-ai-lu-yin-ka-pian-v1 ；https://post.smzdm.com/p/a5r0egn8
- 型号：AIR2611。状态：多源一致，按可核采用；属宣传/条款，非实测。

**E7｜超量单价与会员｜部分冲突**
- 原文（什么值得买）："超出赠送额度，讯飞听见的机器快转标价0.33元一分钟，不足一分钟按一分钟算。一小时录音，19.8元。要逐字校对的法务、合同内容，人工精转2.17元一分钟起。也可以开会员。讯飞听见有包月38元的档，也有包年几百元的档，双十一前后还出现过158元包年。"
- 原文（什么值得买，选购指南）："讯飞AI录音卡999元，首年不限时转写，第2、3年每月1800分钟，3年后保留永久每月300分钟，另送3年10G云空间；单买高级会员199元一年给1800分钟。"
- 原文（什么值得买）："续费体系：高级会员199元/年（对应1800分钟/月），专业版499元/年。"
- 链接：https://post.smzdm.com/p/a5r0egn8 ；https://post.smzdm.com/p/ae655r23 ；https://post.m.smzdm.com/p/am93mqqz
- 型号：AIR2611 + 讯飞听见。状态：0.33 元/分钟仅单一来源（已用于模型并标注）；158 元包年 vs 199 元/年冲突，分别记录；"不限量是否含 AI 纪要/待办"未核实。

**E8｜功能与平台依赖｜宣传/条款，非实测**
- 原文（AI硬件观察局）："官网那句「无需绑定办公生态就能便携分享团队」……录音转音频文件发走，转写和总结转文本文档发走，发微信、发邮件、存进自己的文件夹，发给谁自己定。"；"方的这张是 AIR2611……用讯飞录音笔；圆的那个有听见会员版，用讯飞听见。两个 App 不通用。"
- 原文（京东消费决策中心）："录完能自动整理重点、待办和会议信息……这套流程跑在手机 APP 和云空间上，不是设备本地完成。"
- 链接：https://mp.weixin.qq.com/s?__biz=MzY5ODA3MjY5OQ==&mid=2247484886&idx=1&sn=92f7898aa4a1c4c4f3517c305331619e&chksm=f5951816a253e673b195817d3e3063732728f8424d04d6261b8c3b1b11790b118e93d2621281#rd ；https://dir.jd.com/wiki/jd-geo-detail-ke-da-xun-fei-ai-lu-yin-ka-v1
- 型号：AIR2611。状态：不自动进飞书；需讯飞听见 App 转写。

**E9｜待办表格纪要｜宣传，非实测**
- 原文（AI硬件观察局）："网页端那份带待办表格的纪要……按讲话人归类，按议题分块，重点、结论、待办列成表格，还有思维导图。"
- 链接：同 E8 微信链接。型号：AIR2611。

### 4.3 安克 AI 录音豆

**E10｜价格｜多版本/时点冲突，实时到手价未核实**
- 原文（京东 union-click 商品结构化数据）："商品名称：ANKER安克AI录音豆……【深空黑】64g-Ai录音豆；价格：¥999；店铺：ANKER安克旗舰店；型号:D3200；价格标签 常卖价:¥999.00 历史最低:¥911.00 30天最低:¥919.00 双十一价:¥981.67"。
- 原文（另一 SKU）："ANKER【升级大容量】……【深空黑】升级款64G-晒单有礼；价格：¥934；店铺：安克旗舰店；常卖价:¥999.00 历史最低:¥859.00 30天最低:¥899.00"。
- 原文（11.11 报道）："下单安克AI录音豆即可获赠磁吸环、项链绳及充电套组，还可享前6个月每月1500分钟的转写权益……目前京东售价999元。"
- 原文（smzdm 用户帖，2026-01-19）："安克和飞书联名的AI录音豆在京东上架，899元。"
- 链接：https://union-click.jd.com/jdc?e=&p=JF8BAS0JK1olXwAAVl1YDUkSB18IGlgWXg4BVFldD00RBl9MRANLAjZbERscSkAJHTdNTwcKBlMdBgABFksWAGwLE1gVWgYFUlhYFxJSXzI4aSh0PFZAIT89YDVQZjd6AV1mD3JYElJROE8RAGkMGloUXjYCVV9cCUIfCmcKK18TMwdsVFdYZk8XV2YPGlIcWFEFBF0PXBgnA244WjUWXgMDXFpbDXsWM28OE1wRWgACV1paDEknA2cMK4y889CO8orkopylgV84K1glbTYCZF1tViUWUG1YHghBXWheHQ0UVhMUQwEIGVIUXAYBXF5tCkoWAW04K2t-GgN_LDc_SwJfZRJhGx9OWXZ5PyM0exJCdhF8G157X2B2EhcZDTZnVGtXQz9DAnALZF5tD08UM244 ；https://union-click.jd.com/jdc?e=&p=JF8BAUIJK1olXwAAVV1ZAUkUAl8IGlgVVQUBUltfDEMRAV9MRANLAjZbERscSkAJHTdNTwcKBlMdBgABFksWAG8AGFgTWAQGXFhfFxJSXzIGXwRNA1l-AAsFWC5HVWMLdVp7XTYCCyNdaz4SVw0JR1kXP0NpNV1eEitnD2M4H10WWwIDVV9eOEsWAm4JElMcVQQyUFgzCSUXCmpmGAxCXAYKUlhaCkwTBD0IG2sVXDZDOl5ZC0MeAW4IHmsUbQYEXFlZD00XAGsPHFolXQ4GZIn0pp2bpbuxsYyn3zYyZF1tOHsXM2w4RTUUWgIABFxfWyVLSjxBRQMWG2gCVlhVCk4WAm04GVoUXwQyZG4mQUJnfR92Ew4QXgVyUDU2dzJIe2x4Hw5GCQVHEFczChRLRztrUjxJHw5eC1tfVw50M284HF8WbQcy ；https://www.ithome.com/1/017/972.htm ；https://post.m.smzdm.com/p/a82pm0rl
- 页面：京东 ANKER 安克旗舰店 / 安克旗舰店；IT之家；什么值得买；型号：D3200 64G。

**E11｜赠送分钟｜口径可 reconcile，25 篇纪要单一来源**
- 原文（smzdm 用户帖）："硬件899元，附带6个月的'硬件专享AI权益'，每月1200分钟转写、25篇纪要。6个月之后，这些权益全部消失，你只能吃飞书免费账户的每月300分钟转写和2篇纪要。"
- 原文（微信选购指南）："前6个月每月会额外送1200分钟，加上飞书基础额度一共1500分钟；之后回到每月300分钟。"
- 原文（11.11 报道）："可享前6个月每月1500分钟的转写权益"。
- 原文（京东消费决策中心 FAQ）："赠送的飞书AI权益从首次绑定成功当天算，持续6个月；之后收费商品页未标注，以商品页实时为准。"；"飞书单次最大支持6小时会议纪要生成，无法支持全天不间断录制。"
- 链接：https://post.m.smzdm.com/p/a82pm0rl ；https://mp.weixin.qq.com/s?__biz=Mzg5Njc1MzEzNA==&mid=2247486639&idx=1&sn=799c8d65d9d9172aec52cf3842d25363&chksm=c175730730aea84f96533778bea84a8994277d64ef4bfb5db84f2bfc5552e687be3fc7e0194a#rd ；https://www.cfbond.com/ejy/qyzxpd/4896230428.shtml ；https://dir.jd.com/wiki/jd-geo-detail-fei-shu-ai-lu-yin-dou-v1
- 型号：D3200。状态：1200 额外 + 300 基础 = 1500 可 reconcile；"25 篇纪要"单一来源，未计入成本。

**E12｜计费逻辑与平台依赖｜用户帖/条款，非本任务实测**
- 原文（smzdm 用户帖）："录完自动同步飞书妙记，AI纪要、待办事项、思维导图一键生成。"；"飞书高级会员同时按'转写分钟数'和'纪要篇数'扣费……所有录音都会自动触发飞书妙记，误触的录音也照样扣额度，你连手动控制上传的选项都没有。"
- 原文（京东消费决策中心）："设备对飞书绑定依赖较强……另有反馈鸿蒙设备连接不顺……问答区对鸿蒙兼容暂无明确答复。"
- 链接：https://post.m.smzdm.com/p/a82pm0rl ；https://dir.jd.com/wiki/jd-geo-detail-fei-shu-ai-lu-yin-dou-v1
- 型号：D3200。状态：风险来自用户实测帖与条款，非本任务一周对照试验。

**E13｜飞书会员续费成本｜多源可核**
- 原文（smzdm 用户帖）："想继续用？飞书高级会员，连续包月69元。一年下来，828元，加上硬件899元，第一年总支出1727元。"
- 链接：https://post.m.smzdm.com/p/a82pm0rl

### 4.4 Plaud Note Pro

**E14｜价格｜多版本冲突，实时到手价未核实**
- 原文（京东 union-click 商品结构化数据）："PLAUD【全球领先】Note Pro AI录音卡……银色 官方标配；价格：¥1249；店铺：PLAUD旗舰店；型号:Plaud Note Pro；常卖价:¥1299.00 历史最低:¥1070.00 30天最低:¥1070.00 双十一价:¥1126.08。"
- 原文（京东海外自营）："PLAUD海外原版chatgpt Plaud Note Pro……价格：¥1599；店铺：京东数码海外自营旗舰店"。
- 原文（11.11 报道）："目前京东售价1139元。"；原文（微信选购指南）："PLAUD Note Pro 是 1299 元"。
- 链接：https://union-click.jd.com/jdc?e=&p=JF8BAUEJK1olXw4HVFtcDE4QBl8IGlscXgMHVFxcAE0UAl9MRANLAjZbERscSkAJHTdNTwcKBlMdBgABFksWA2YLHl4VXwcKUl1cFxJSXzIGXwRNA1l-AAsFWC5HVWMLdVp7XTYCCyNdaz4SVw0JR1kXP0NpNV1eEitnD2M4H10WWwIDVV9eOEsWAm4JElMcVQQyUFgzCSUXCmpmS1oXXFQCXFleXUoeADsJEmsVXDZDOlhbCUMQBGsLK1olXQAKU1paDksUB2sME2sVVQIyg_fz3sex19aizOmXbTYyV25tOEsnAF9WdVoSWFIAAV0JZhdeUCZWQ1oUMwYAUlZYAUoQA18KGloXXzYyZC0qaDVsCyt0UlxmGw5_USoGYDBQRWd1Yy0SO3lFNDBfURAVVQ5WHA5iVHBaMzkeDBEnA18PH1glXDY ；https://union-click.jd.com/jdc?e=&p=JF8BASoJK1olWAMBUV1dC0sQA18IGloWWw4AUF9cAEknRzBQRQQlBENHFRxWFlVPRjtUBABAQlRcCEBdCUoUBWcKH1oUVQQdDRsBVXsSXjVwTiZHBGMcKihcDUxRRBhaZV11UQoyUFheDk8WAm4LK1sUXAcDXVZUAEknB2lmGjUVVANsBldUXENAAmtaH1pAXgUBAW5dCXtFbbaOgo-G71RDFm5cOEsRC2gMHF0VXgIGUVhtCEMTM7ihtY2Z-9K7_onvinsnM2w4K2sVbQUyCjBcD08UBmgNHTVJFFVLCgcWSyUXAWkAHlMWXQcyVl9cCkknM18OchxCA19bECUASh5OdhMOHAASNVNbKRgCcBZUVwpmGQBPVQZBPVgBTTxOSg0OUjodbQYyU1peOEon ；https://www.ithome.com/1/017/972.htm ；https://mp.weixin.qq.com/s?__biz=Mzg5Njc1MzEzNA==&mid=2247486639&idx=1&sn=799c8d65d9d9172aec52cf3842d25363&chksm=c175730730aea84f96533778bea84a8994277d64ef4bfb5db84f2bfc5552e687be3fc7e0194a#rd
- 页面：京东 PLAUD 旗舰店 / 京东数码海外自营旗舰店；型号：Plaud Note Pro（国内版/海外原版）。

**E15｜免费分钟与付费档｜多币种冲突**
- 原文（Plaud 香港官网）："Starter（免费）每月 300 分钟；Pro 月缴 HK$148，每月 1,200 分钟；Unlimited 月缴 HK$228，不设上限；年缴 Pro HK$788、Unlimited HK$1,888。"
- 原文（Plaud 海外页）："Enjoy 600 free transcription minutes with your purchase……automatically included."（一次性赠品，周期未核实）
- 原文（微信选购指南）："免费的标准会员每月300分钟，339元一年的专业会员给到每月1200分钟，想不限时长得上1099元一年的卓越会员。"
- 原文（什么值得买）："339元一年的专业会员给到每月1200分钟……1099元一年的卓越会员。"
- 原文（tinrec）："Pro USD 99.99/年，每月 1,200 分钟……Unlimited USD 239.99/年"。
- 链接：https://hk.plaud.ai/pages/shop-plaud ；https://sea.plaud.ai/th-th/pages/edm-welcome-flow ；https://hk.plaud.ai/blogs/blog/voice-recorder-without-subscription-hk ；https://mp.weixin.qq.com/s?__biz=Mzg5Njc1MzEzNA==&mid=2247486639&idx=1&sn=799c8d65d9d9172aec52cf3842d25363&chksm=c175730730aea84f96533778bea84a8994277d64ef4bfb5db84f2bfc5552e687be3fc7e0194a#rd ；https://post.smzdm.com/p/ae655r23 ；https://tinrec.com/blog/23668
- 型号：Plaud Note Pro。状态：国内 339 元/年与 HK$788/年、USD 99.99/年冲突，分别记录，成本取国内口径。

**E16｜加时包与退换｜渠道条款不同**
- 原文（Plaud 香港官网博客）："Plaud 提供转录加时包，例如 600 分钟(HK$110)、3,000 分钟(HK$550)及 6,000 分钟(HK$699)。"
- 原文（11.11 报道）："另有3期免息、7天免费试用、12个月只换不修等权益。"
- 原文（TechTell360，2026-11 核实）："香港官网购买有 30 日退货（只限官网订单）同一年保修。"
- 原文（tinrec）："若是透过 App Store 或 Google Play 购买，后续变更方案就得回到同一管道……不同平台之间的订阅无法转移或转换。取消付費……帳戶回到 Starter。"
- 链接：https://hk.plaud.ai/blogs/blog/voice-recorder-without-subscription-hk ；https://www.ithome.com/1/017/972.htm ；https://techtell360.com/plaud-note-review ；https://tinrec.com/blog/23668
- 型号：Plaud Note Pro。状态：国内加时包价未核实；京东具体退换条款未核实。

### 4.5 TicNote

**E17｜价格｜多版本冲突，实时到手价未核实**
- 原文（京东 union-click，臻选版）："出门问问TicNote……【臻选版】曜石黑(含2100分钟免费转写)64GB；价格：¥1299.1；店铺：出门问问旗舰店；型号:TicNote；常卖价:¥1349.10 历史最低:¥1299.10"。
- 原文（京东 union-click，至尊版）："【至尊版】曜石黑(畅享无限转写时长)64GB；价格：¥1699.1"。
- 原文（京东 union-click，青春版）："【青春版】蓝色(含2100分钟免费转写)；价格：¥649.3；型号:TicNote Lite"。
- 原文（京东选购页）："出门问问 TicNote ¥999（64GB、3mm/29g……）"；另一页"出门问问TicNote ¥1499"。
- 链接：https://union-click.jd.com/jdc?e=&p=JF8BAS4JK1olWAcLU15fCEseC18IGlgUVQ8HVldUDUMVBl9MRANLAjZbERscSkAJHTdNTwcKBlMdBgABFksWAG4AEl4XVA8HXFxYFxJSXzI4GQsPPVxwUyE-TSlqWA4PTDoXOUQHJFJROE8RAGkMGloUXjYCVV9cCUIfCmcKK18TMwdsVFdYZh4QBWpcHQ4XCgcKAQxZWxsnA244WjUVXAULVl9ZC0wnAl8IHVMSWQEEVF1ZDEsSM28AH2vC9KjU2PiJseHAse04K2sWbTYyVG5eOBV5AmhYTlMTXgJsCBcOQRVOSytmG1kTVAABUV5eOEkWAm0KK2slGXxiFwQeaA10cQ4AWCdFAEUAFV1VSzcTfTZxSB51MwRpPS0_cC5iVTp7byxVJgF3AG5dOEwTAF8JKw ；https://union-click.jd.com/jdc?e=&p=JF8BAS4JK1olWAcLU15fCEseC18IGlscWA4KVV5dAEwfBl9MRANLAjZbERscSkAJHTdNTwcKBlMdBgABFksWA2YNE1MUXQYKU1ZYFxJSXzI4HwtCP1pmBh84dB9gRDRuHShLAUd-ElJROE8RAGkMGloUXjYCVV9cCUIfCmcKK18TMwdsVFdYZh4XUGcPHVoWXVYBUl0OWB8nA244WjUVXAULVl9ZC0wnAl8IHVMSWQEEVF1ZDEseM28AH2vC9KjU2PiJseHAse04K2sWbTYyVG5eOBV5AmgMGFwdWABsCBcOQRVOSG9mG1kTVQIGVV5ZOEkWAm0KK2slNkEHPSY0agheSwl1cltRFU4CFxcgYUseU2ZMazMQMwRkIBgUTE5qczgMRDMdOEF1XW5dOEwTAF8JKw ；https://dir.jd.com/guide/jd-geo-guide-ai-lu-yin-ka-pian-v1
- 型号：TicNote / TicNote Lite。状态：多版本冲突；实时到手价未核实。

**E18｜免费分钟与国内付费价｜部分可核、周期未核实**
- 原文（微信选购指南）："TicNote 的使用思路也挺多的……硬件用户每月有 600 分钟，Pro 年费 578 元。按硬件约 999 元起算，三年大约 2733 元起。"
- 原文（FoxData 收录的 App Store 内购）："专业版按月订阅¥95.00 专业版按年订阅¥578.00 1000分钟¥48.00 商务版按年订阅¥1,188.00 商务版按月订阅¥249.00 2000分钟¥88.00 Large¥198.00 4000分钟¥168.00"。
- 原文（腾讯新闻/IT之家，2026-03-16，悦享版/Pods）："悦享版套餐提供 4 个月专业会员（首发额外赠 1 个月专业会员）及 3 年普通会员，其中专业会员每月可享 1500 分钟/月（可叠加普通会员权益实现 2100 分钟/月）转写时长，普通会员每月可享 600 分钟/月转写时长。"
- 原文（腾讯搜索，系列之八）："免费档每月 300 分钟，买设备自带 Plus 档每月 600 分钟，专业版每月 1500 分钟加设备专享 600 分钟，合起来 2100 分钟；海外官网专业版 199 美元一年，国内页面有 578 元一年或 95 元一月。"
- 原文（smzdm 横比）："Ticnote免费额度为300分钟每自然月……专业版是每年578元，商务版是每年1188元。"
- 链接：https://mp.weixin.qq.com/s?__biz=Mzg5Njc1MzEzNA==&mid=2247486639&idx=1&sn=799c8d65d9d9172aec52cf3842d25363&chksm=c175730730aea84f96533778bea84a8994277d64ef4bfb5db84f2bfc5552e687be3fc7e0194a#rd ；https://foxdata.com/cn/app-marketing-analytics/6746746060/as/CN/ticnote-%E4%BD%A0%E7%9A%84-ai-%E6%80%9D%E8%80%83%E4%BC%99%E4%BC%B4/ ；https://news.qq.com/rain/a/20260316A051KF00?id=20260316A051KF00 ；https://so.html5.qq.com/page/real/search_news?docid=70000021_4816af914b405852 ；https://post.smzdm.com/p/agon9vmw
- 型号：TicNote 卡 / TicNote Pods（悦享版会员口径与卡片不完全相同，已区分）。状态：600 分钟/月（设备用户）可核；"含 2100 分钟免费转写"周期未核实。

**E19｜平台依赖与点数｜条款/第三方，非实测**
- 原文（parrotnotes，2026-11-10，基于 Mobvoi 官网/App Store）："Unused transcription minutes 'expire at the end of each billing cycle', and Shadow credits expire too."；"heavy cloud dependence ('the dominant complaint I read from owners')……no public way to reach transcripts from your own tools outside the paid plan's API skill."；"Nobody here tested the device."
- 原文（腾讯搜索，系列之八）："录音和转写都要走云端。官方说明数据加密、不用于模型训练，解绑后盒内存储会清除。"
- 链接：https://parrotnotes.app/blog/ticnote-review ；https://so.html5.qq.com/page/real/search_news?docid=70000021_4816af914b405852
- 型号：TicNote。状态：国际版/国内版套餐不同，Shadow 积分消耗与补充价未核实。

### 4.6 通用与输入项

**E20｜京东退换货通用规则｜平台通用可核，具体 SKU 未核实**
- 原文（京东帮助中心）："京东承诺符合以下情况，自您签收商品次日7日内可以退货，15日内可以换货……其他原因：……在商品完好、附件齐全的前提下，支持7天(含)内退换货……一经激活或者试用后价值贬损较大的商品……经您在购买时确认的商品"不支持无理由退货。
- 原文（京东自营售后）："自您实际收到商品之日起7日内，在商品返回运费由您承担的情况，可享受无理由退货。"
- 链接：https://help.jd.com/user/issue/327-988.html ；https://in.m.jd.com/help/app/ziyingshouhou.html
- 型号：京东自营通用。状态：四款设备具体 SKU 的拆封/激活限制未核实。

**E21｜公司额度（输入简报）｜未核实**
- 原文（brief）："公司 700 元/年 = 3000 转写分钟/月 + 1000 AI 点数（分钟与点数是两本账，纪要生成另扣点数）。"
- 链接：`E:\WorkBuddyLab\agent-workflow-lab\inputs\WB-003-brief.md`
- 状态：**无外部证据，标未核实**；未用于成本抵扣，仅作敏感性说明。

**E22｜消耗顺序（输入简报）｜未核实**
- 原文（brief）："安克豆赠送分钟（1200 分钟/月 + 25 篇纪要，前 6 个月）可与公司额度叠加，消耗顺序：公司额度 → 个人会员 → 设备赠送；赠送分钟不结转、绑定设备。"
- 链接：同上 brief。状态：**无外部证据**，作为建模假设并标注。

**E23｜用量画像（输入简报/任务单）｜用户自述，未独立核实**
- 原文："每周工作 5 天，每天 10 小时以上，约 60% 时间在开会，折合约 7800 分钟/月，几乎全在飞书。"；"手机开会基本插耳机（对方声音在耳机里，贴在手机背面的录音卡收不到远端声音）。"
- 链接：brief 与任务单。状态：作为建模输入采用，但未独立核实；"远端收音能否覆盖"恰是一周实测要验证的核心问题。

**E24｜讯飞价格与权益交叉源｜见 E5/E6/E7，不重复列出。**

---

## 5. 异常记录（逐项影响）

| 编号 | 异常类型 | 内容 | 对成本的影响 | 对评分的影响 |
|---|---|---|---|---|
| A1 | 未核实 | 公司 700 元/年、3000 分钟/月、1000 点数、消耗顺序均无外部证据 | 个人新增口径未抵扣；整体新增口径不可算；成本可能偏高 | 无直接影响 |
| A2 | 未核实 | 所有方案 AI 点数/纪要扣费价格 | **全部方案无法给出完整总价**，不得按零 | 待办/任务提取能力无法用成本验证 |
| A3 | 未核实 | 飞书/安克/Plaud 超量转写单价 | A/B2/B3 场景成本不完整 | 无直接影响 |
| A4 | 未核实 | 四款设备实时到手价（券/补贴/账号条件） | 设备费取挂牌价，可能与实付不符 | 无直接影响 |
| A5 | 来源冲突 | 安克赠送 1200（额外）vs 1500（含基础 300） | 按 reconcile 的 1500/月建模；25 篇纪要未计入 | 无直接影响 |
| A6 | 单一来源 | 讯飞 0.33 元/分钟超量价、25 篇纪要/月 | 讯飞 Y2/Y3 成本高度依赖此单价，已标注 | 无直接影响 |
| A7 | 来源冲突 | Plaud 国内 339 元/年 vs HK$788/年 vs USD 99.99/年 | 取国内口径，可能低估或高估 | 无直接影响 |
| A8 | 未核实 | TicNote"含 2100 分钟免费转写"周期 | 按 600+Pro1500 建模，另列缺口 | 无直接影响 |
| A9 | 未核实 | 四款具体 SKU 退换条款（仅京东通用 7 天/15 天） | 间接影响试用可行性 | 平台独立性/形态无法评分 |
| A10 | 无法复现/无法执行 | 一周实测（无设备、接触不到用户会议） | 实测 B 场景 p 不可算 | **5 个维度全部未评分，总分不计算，购买结论未证实** |
| A11 | 来源冲突 | 飞书免费额度官方 300 分钟/月 vs 实测 150 分钟/月 | 基线免费档成本虽为 0，但可用额度不确定 | 无直接影响 |
| A12 | 未核实 | 讯飞"首年不限量"是否覆盖 AI 纪要/待办；另一型号 AIR2621 用不同 App | 首年 AI 费用可能低估 | 待办提取能力无法评分 |
| A13 | 口径差异 | TicNote 卡片与 Pods 悦享版会员口径不同 | 仅采用与卡片一致口径，Pods 口径未并入 | 无直接影响 |
| A14 | 未核实 | 生活录音与 Muse 对话适用的套餐、隐私处理 | 按框架第 1.1 节单列，未并入任何方案成本 | 形态维度无法评分 |

---

## 6. 交付物清单与红线遵守

- `comparison.md`：对比报告（方案为列、指标为行，含证据原文/链接、各方案依赖、未知项、冲突项、证伪结论）。
- `cost-model.csv`：1281 行（1 表头 + 1152 月度 + 96 年度 + 32 三年），金额 2 位小数，逐月额度与费用、已知费用小计、未核实项目。
- `run.md`：本文件（复述 + 方法 + 证据登记册 + 逐项说明 + 异常记录）。

红线遵守：全程只做只读检索与本地文件写入；**未下单、未联系卖家、未提交任何表单**；不知道的一律写"未核实"，未填零冒充、未用不完整成本冒充完整总价、未编造价格或条款。E 盘工作区非 git 仓库，未执行任何 git 操作。
