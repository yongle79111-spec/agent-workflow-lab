# V16 解析器专项审计与系统性修复报告（基于 8d1d5de）

## 根因审计（链路逐段）
| # | 缺陷 | 根因 | 触发 | 影响 | 严重度 | 修复 |
|---|---|---|---|---|---|---|
|1|箭头自化[↓忌][↑禄]误入生年四化|括号标注逐字扫描, 禄权科忌字即判生年四化, 不识别箭头语义|原生格式箭头标记|生年四化污染→落宫/推演全错|高|标注严格分类: ↓离心/↑向心自化, [生年X]明示, [化X]/[X]简写, 互不串扰|
|2|小星/神煞字段名成星曜|小星/神煞键未处理, 整行落入无键星曜行容错, 字段名被当星名|小星:/神煞:行|虚假星曜入宫|高|小星/杂曜/神煞入small_stars; FIELD_NAMES守卫; parse_star_list剥字段前缀|
|3|四化/亮度冲突先到先得静默|transform/brightness仅首值保留|同星多标注冲突|静默错误不可追踪|中|明示优先于简写; 同级冲突记录conflicts并降级清空|
|4|生年四化行与星曜标注冲突静默|派生只填空不核对|两处不一致|下游用错值无标记|中|冲突记录completeness.conflicts+degraded传递|
|5|时间体系混杂|小限/流年虚岁/大限四化/流年四化无字段|混合输入|虚岁冒充公历/大限四化冒充生年|中|minor_limit_ages/annual_ages/decade_transforms/annual_transforms隔离|
|6|completeness只查有值|无六态/来源|解析失败与原文缺失不分|错误通过完整性检查|中|field_states六态(recognized/missing/parse_failed/conflict/unsupported/empty)+parse_failed/unsupported/conflicts清单+palace.source_lines+provenance|
|7|串宫/标签/五行局(历史)|已于547c616/8d1d5de修复|未知标题等|—|—|保留并纳入黄金集H/F与不变量4/5回归|

## 缺陷及修复对照
见上表; 推演权重/命理规则/表达层/情境决策未改。下游独立缺陷: 未发现需重大改动者; engine/rules不读small_stars(小星不参与计分, 与修复前字段名误入minor相比为纠正)。

## 黄金基准与不变量
- golden/golden.json: A-L十二例, 人工构造脱敏, expected人工独立核对非解析器生成; test_golden.py逐字段比对。
- test_invariants.py: 10项不变量(自化不改生年/宫序/空白标点/未知字段/删宫/标签序/同义格式/确定性/缺失不造/下游账本稳定)。

## 修复前后测试
- 修复前复现: 太阳[旺][↓忌][↑禄]→transform=忌(错); 小星行→星曜"小星"(错)。
- 修复后: transform=None, self_transform=[忌离心,禄向心]; small_stars=[天喜,副截]。
- 全链路: V12 23 + V13 9 + V14 8 + V15 7 + V16 8 + 黄金1(12子例) + 不变量10 + 解析回归8 = 全过。
- 性能: 原生样例解析中位0.93ms(200次); pipeline端到端正常。退出码/数量不作正确性证明, 以逐字段比对为准。

## Windows独立验收命令
```
cd skills\ziwei-v16
python -m unittest test_golden test_invariants test_parser_regression -v
python pipeline.py samples\native_sample.txt --age 45
```
真实命盘验收由Windows Codex以其持有命盘独立执行, 开发方未获取预期答案。

## 未覆盖格式及已知限制
- 未见过的文墨专业版字段落入unparsed/unsupported并标记, 不伪造识别。
- 复合亮度标注(庙旺连写)降级unparsed_annotations。
- 权重启发式未经预测有效性验证(既有限制不变)。

## 安装及回滚(Windows)
安装: 复制skills/ziwei-v16整目录, Python3标准库无依赖。回滚: git checkout 8d1d5de -- skills/ziwei-v16 或使用V11.1 Personal Stable包。
