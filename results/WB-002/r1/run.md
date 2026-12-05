# WB-002 执行说明

## 1. 输入

- 文件：`E:\WorkBuddyLab\agent-workflow-lab\inputs\WB-002.csv`
- 内容：4 行商品数据，表头为 `item, quantity, unit_price`。

| item   | quantity | unit_price |
|--------|----------|------------|
| cable  | 5        | 9.90       |
| plug   | 2        | 15.00      |
| switch | 1        | 42.50      |
| tape   | 6        | 3.20       |

本次读取为只读，未改动任务单与输入文件，也未触碰仓库其他目录。

## 2. 计算方法

1. 以 CSV 方式逐行读取数据（表头跳过）。
2. **row_count**：数据行数，共 4 行。
3. **total_quantity**：所有行的 `quantity` 求和，按整数处理。
4. **total_amount**：逐行计算 `quantity × unit_price`，再求和，结果保留 2 位小数。为避免二进制浮点误差，金额使用十进制（Decimal）精确运算。

逐行金额：

- cable：5 × 9.90 = 49.50
- plug：2 × 15.00 = 30.00
- switch：1 × 42.50 = 42.50
- tape：6 × 3.20 = 19.20

合计：49.50 + 30.00 + 42.50 + 19.20 = 141.20

## 3. 结果

- `row_count` = 4
- `total_quantity` = 5 + 2 + 1 + 6 = 14
- `total_amount` = 141.20

写入 `summary.json`：

```json
{
  "row_count": 4,
  "total_quantity": 14,
  "total_amount": 141.20
}
```

## 4. 异常与说明

- 读取与计算过程中未遇到异常：所有 `quantity` 均为合法整数，`unit_price` 均为合法十进制金额，无空行、缺列或格式错误。
- 金额采用十进制精确运算，无四舍五入争议，最终结果本身即为 2 位小数。
- 复核方式：按上表逐行乘积相加即可重新得到 141.20，无需猜测算法。
