# 两层审查（skill）

来源：WB-001、WB-002，均通过终审。2026-12-06 沉淀。

## 流程

1. Muse 初审：独立重算全部数字，不看 WorkBuddy 的计算过程只看结果；检查交付物齐全、run.md 可复核；异常记录是否诚实。写 reviews/<TASK-ID>/r1.md（main 分支），结论 PASS 或 FAIL，FAIL 写明打回原因。
2. Codex 终审：Muse 把任务、输入、交付物、初审结论一起交给 codex exec 独立复核；Codex 的结论追加进同一份 reviews/<TASK-ID>/r1.md。

## Codex 调用要点

- 命令：codex exec --skip-git-repo-check ... </dev/null（必须关 stdin，否则 Codex 会停在 "Reading additional input from stdin..."）。
- 终审结论以 Codex 为准；Codex 说通过才算通过。
- 记录 Codex session id、模型、token 数。

## 原则

- 初审和终审都要独立重算，不能只看 WorkBuddy 自称的结果。
- 流程缺口（如“E 盘不是 git 仓库所以无法按分支交付”）记为流程问题，不算工作质量问题，但要写进 review 留档。
