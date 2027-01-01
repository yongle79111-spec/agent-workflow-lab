# 紫微 V16 整合版（100X 整合节点）

V11.1 表达 + V12 结构化/规则 + V13 三路线/冲突/反证 + V14 反馈闭环 +
V15 情境决策，一条流水线统一入口。不含真实命盘，不含 v3.3 本体。

## 安装
- Windows 本地版：解压本目录，Python 3.10+ 标准库即可，无第三方依赖。
  Full 版另需 PC v3.3 本体（本地路径自行指定，不随包分发）。
- GitHub 版：`agent-workflow-lab/skills/ziwei-v16/`，手机 Codex 连 PC
  会话可跑 pipeline；云端环境无 Python 执行时降级为读 SKILL+expression
  由宿主模型推演，明说降级。
- 其他 Agent：读 SKILL.md + expression-lite.md，调用 pipeline.py 取账本。

## 最简指令
「读 ziwei-v16/SKILL.md，按 V16 解这张盘：[文墨天机文本]，问题是：[…]」
可指定 A 快速/B 专项/C 完整/D 阶段模式（表达深度，见 expression-lite）。

## 成品样例
`samples/sample_chart.txt`（合成盘）：
`python3 pipeline.py samples/sample_chart.txt --age 45 --topic 事业 --options "留任;跳槽"`
输出账本含六主题方向、冲突、机会风险、趋吉避凶、情境与决策对比。

## 回滚
不引用本目录即回 V11.1 Personal Stable（冻结版保留不动）；
V12–V15 原目录保留，可单独调用。

## 已知限制
- 权重/计分/归因均为启发式，未经预测有效性验证，不宣称准确率。
- parser 按常见文墨导出格式实现，未覆盖格式落 unparsed 不误解析。
- 格局表为预定义子集；信号强度判断未完全程序化。
- Codex 终审为静态审查，测试由执行方实跑。
