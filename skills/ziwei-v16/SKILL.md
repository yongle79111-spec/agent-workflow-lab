# 紫微 V16 整合版 Skill

## 入口
读本文件 + `expression-lite.md` 即可。后台计算走 `pipeline.py` 统一入口，
不要手动拼 V12–V15 模块，不要把代码读进上下文。

## 流程
1. 用户给文墨天机命盘文本，存为文本文件。
2. 运行：`python3 pipeline.py <命盘文本> [--age N] [--year YYYY]
   [--topic 事业] [--facts "事实;事实"] [--options "选项A;选项B"]`
3. 读输出账本 JSON：topics 综合方向/强度/依据/反证、conflicts 冲突、
   opportunity_risk、quji_bixiong、scenario、decision。
4. 按 `expression-lite.md` 组织前台语言：单判断主线、依据贴判断、
   条件进「如果」、验证落到下一次可见变化；四层是核对清单不是正文目录。
5. 反馈可选：`--feedback 符合 --consent` 才落盘，默认不存。

## 纪律
- 账本方向/强度/时段/不确定性原样保留，不升级不抹平；冲突与反证要说。
- degraded 非空或 completeness.missing 非空时明说缺什么、判断降级到哪。
- 用户事实与推演分开，不回填为证据；不虚构流年四化与事件。
- 权重计分是启发式，未经预测有效性验证，不宣称准确率/倍数。
- 高风险事项（医疗/投资/法律）不替代专业判断。
- Lite/Full：本包为整合 Lite（程序化后台+表达层）；Full = 本包 + PC v3.3 本体，
  v3.3 不在本包内，手机云端环境读不到时明说降级。
