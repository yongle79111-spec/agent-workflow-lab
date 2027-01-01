# V11.1 Personal RC2（候选，未冻结、未覆盖正式版 v3.3）

统一入口：让 Agent 先读本目录 `SKILL.md`，再贴文墨天机命盘文本+问题（可指定 A/B/C/D 模式）。
最简指令：「读 <本目录>/SKILL.md，按 V11.1 解这张盘：[命盘文本]，问题是：[…]」

## Lite 与 Full 版本边界
| | Lite（GitHub/手机） | Full（Windows/PC） |
|---|---|---|
| 内容 | 本目录全部文件（SKILL+expression-lite+modules+interfaces） | Lite 全部 + PC v3.3 本体（原始工作区，不在本包内） |
| 推演后台 | 宿主模型按本规则推演，须明说降级 | v3.3 本体推演 + V11.1 表达/决策层 |
| 位置 | agent-workflow-lab `skills/ziwei-v11-trial/` | 本目录复制到 PC 后与 v3.3 同机使用 |
| 不得宣称 | 完整组合版 | — |

## 路径说明
包内引用均为相对路径（SKILL.md 同级 `expression-lite.md`、`modules/`、`interfaces.md`；modules 分片引用上级 上级目录的 expression-lite.md）。复制整个目录到任意位置可用，不依赖绝对路径。v3.3 本体路径仅 Full 版说明用，Lite 不需要。

## 平台
- 手机 Codex：读 GitHub 仓库 仓库 skills/ziwei-v11-trial/ 下的 SKILL.md 起步，按 SKILL 按需加载表读分片。
- PC Codex：读本目录 SKILL.md + v3.3 本体。
- 其他 Agent：支持读 Markdown 即可；不支持文件读取时粘贴 SKILL.md+expression-lite.md+所需分片全文。

## 切换与回滚
读本目录=V11.1；不读、只用 v3.3=正式版；停止引用即回滚，无残留。未经用户确认不替换正式版、不冻结。
