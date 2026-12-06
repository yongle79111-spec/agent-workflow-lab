# CSV 汇总任务（skill）

来源：WB-001、WB-002，均通过终审。2026-12-06 沉淀。

## 任务

读 inputs/<TASK-ID>.csv（列：item,quantity,unit_price），算 row_count、total_quantity、total_amount（保留 2 位小数），写出：

- results/<TASK-ID>/r1/summary.json：字段 row_count / total_quantity / total_amount
- results/<TASK-ID>/r1/run.md：输入、方法、逐行计算、结果、异常记录

## 必须遵守

- 金额用 Decimal（或等价精确十进制）计算，禁止 float 累加，避免 0.1 误差。
- 任务单不写核对值；Muse 私藏核对值，收到结果后独立重算比对。
- WorkBuddy 开工前先复述：输入是什么、要算什么、交付物是什么、写到哪个目录。
- 异常要如实写进 run.md（例如“E 盘工作区不是 git 仓库，无法自行提交分支”），不许瞒报。

## 验收标准

- 三个数与独立重算完全一致；summary.json 字段齐全；run.md 能让人不看任务单就复核全过程。
