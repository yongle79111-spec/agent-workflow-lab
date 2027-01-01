# 100X 接口统一规范（三线共同遵守）

## 数据等级
S真实核实 / A授权命例 / B外部题库 / C程序枚举 / D生成解读。合成与枚举永不冒充真实验证；同源生成-训练-评审禁止宣称独立验证。

## 特征表示（features.py 为参考实现）
- `star_palace: {星: 宫}`、`palace_stars: {宫: [主星]}`、`transforms: {星: 禄/权/科/忌}`、`wuxingju`
- 特征键：`星@宫`、`星化X`、`星+星@宫`（sorted）、`空宫@宫`
- 输入基准：V16 parser 输出（palaces list，major_stars/minor_stars）

## X1 数据库线（x1/）
产出可查询样本库（DuckDB/Parquet），接口 `rarity(feature)->{count,total,pct}`；真实分片接入须标注来源/许可/口径差异（流派/四化/亮度/历法）。

## X2 格局规则线（x2/）
产出可执行规则引擎，接口 `evaluate(feat)->[{pattern,desc}]`，含成立与破格条件；与文墨/V16 口径差异登记不覆盖，KD-1 保留。

## X3 反事实评测线（x3/）
接口 `similarity(a,b)`、`nearest(feat,rows,k)`、`counterfactual(feat)`、`statement_coverage(rows,pattern)`；人工改单变量仅敏感性分析。

## 反馈账本（feedback.py，X6 预览）
事前冻结命中条件+哈希，六指标分离（贴切/易懂/新信息/愿付费/事件准确/建议有效），默认不存身份信息。

## 验收
每线自测全过+Codex终审（codex-call包装）；汇总以 demo.py 端到端为准；V16 冻结不动。
