# 100X 整合验收交付

执行者清单：VM 子代理整合实现（VM 仓库整合）/ Codex 终审（codex-call 包装）/
Muse 协调初审。V16 冻结未动。

## 成品
- `alpha2.py` 统一入口：Alpha(X5: V16账本+X1稀有度+X2格局+X3反事实降权)
  + X4 时间分层融合（本命/大限/流年并列展示，judgment_source 明示
  主判断来自 Alpha/V16、X4 未参与主判断与入账）
  + X6 预测账本自动入账接口（默认关，consent 严格 True +
  hit_condition/valid_until/case_id 齐全才落盘，缺一拒绝说明原因）
- `BASELINE.md` V16 基线对照（稀有度/相似/反事实/通用断语占比/时间分层）
- X4 主题缺失/分层不全显式降级，不静默空层

## 验收证据（可复现）
环境：`~/workspace/tools/100x-venv/bin/python`（duckdb 可用）
- `integration/test_integration.py` 9 项全过：分层齐全、缺年份降级、
  账本默认关、consent 变体 False/None/0/1/"true" 全拒绝不落盘、
  严格 True 成功入账+哈希链校验、未知主题 X4 显式降级、Alpha 字段完整
- 全链路回归：test_100x / x2(8) / x3 / x4(12) / x5(6) / x6(15) / integration(9) 全过
- 端到端：`alpha2.py native_sample.txt --age 45 --year 2027 --topic 事业`
  输出主判断+格局+反事实+行动+时间分层（本命混合/大限支持/流年无法确定）

## Codex 终审
首审 FAIL 3 must-fix（X4 静默缺失、BASELINE 数字映射、验收证据缺失），
已逐项整改；补审结论见提交记录。

## 限制
稀有度全库 518,400 盘 C 级口径（四化键经宫位翻译命中全库，未知特征标 unknown 不报0%）；相似 nearest 未接
全库实查；权重启发式未经预测有效性验证；账本为预测记录能力，非学习闭环已运行。
