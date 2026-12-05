# WB-001 r1 运行说明

## 输入
- 文件：`inputs/WB-001.csv`
- 内容：3 行商品数据，表头为 `item, quantity, unit_price`。

| item    | quantity | unit_price |
| ------- | -------- | ---------- |
| housing | 2        | 18.50      |
| lens    | 3        | 12.00      |
| bracket | 4        | 3.25       |

## 计算方法
1. `row_count`：数据行数（不含表头），逐行计数。
2. `total_quantity`：所有行的 `quantity` 相加：`2 + 3 + 4 = 9`。
3. `total_amount`：逐行计算 `quantity × unit_price` 后求和，最后保留 2 位小数：
   - `2 × 18.50 = 37.00`
   - `3 × 12.00 = 36.00`
   - `4 × 3.25 = 13.00`
   - 合计：`37.00 + 36.00 + 13.00 = 86.00`

## 结果
- `row_count`: 3
- `total_quantity`: 9
- `total_amount`: 86.00

结果已写入 `results/WB-001/r1/summary.json`。

## 异常记录
- 计算过程中未遇到数据异常：每行 `quantity` 和 `unit_price` 均可解析为数字，无空值或格式问题。
- 交付方式异常：任务单要求在 `work/WB-001-r1` 分支提交，但 `E:\WorkBuddyLab\agent-workflow-lab` 当前不是 Git 仓库（也未发现父级 `.git`），因此本次未能创建分支和提交。文件按用户要求写入了 `results/WB-001/r1/`。
