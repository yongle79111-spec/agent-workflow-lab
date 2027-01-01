# X7 专用模型验证审计（mango91Ei/mllmm-open-source-s22-model）

执行者：VM子代理（VM研究任务）；终审：Codex（codex-call包装，静态审查）。
提交 pin：782d0354915f44975b4f2102830a7fa5ad340fe1（init commit，2026-12-19，唯一提交）。

## 底座与权重（实查）
- GGUF 元数据（range 头解析）：architecture=qwen2，size_label=3.1B，36层，embedding 2048，
  FFN 11008，heads 16/KV2，context 32768，name=Merged_S22_Ca_Truefp16，434 tensors，GGUF v3。
  与 Qwen2.5-3B 规格相符（3.09B/36层/2048/32K）；作者声明底座为 Qwen2.5，
  实际衍生链（merged_s07_fact 来源）尚未独立核实，架构匹配不等于身份确认。
- 权重：wh-ai-psa-s22-Q4_K_M.gguf，1,929,902,656 B，Git LFS；Q8_0 3.06GB / F16 5.75GB 在百度网盘（未取）。
- 训练：QLoRA 续训 S05→S22（训练仓 configs/s22.yaml：lr1.5e-5，1 epoch，max_len3840，rank16 fresh），
  基座路径 out/merged_s07_fact（来源未明示）；训练数据不在仓内（「真实盘例」为作者声明，未核实）；
  门禁：盘级 N2 四化全覆盖≥95%、结构16/16、分数由规则引擎算、确定性收口层回填。
  评估为作者自有 80 条早验集，指标口径是结构/覆盖，非预测准确性；无独立第三方评测。

## 许可（重大冲突）
- 仓内 LICENSE 为 Apache-2.0 全文，README 称「代码与权重 Apache-2.0，可商用；底座 Qwen2.5 同为 Apache-2.0」。
- 但 Qwen2.5-3B 官方许可为 Qwen Research License（非商用），非 Apache-2.0
  （Qwen2.5 家族仅 0.5/1.5/7/14/32B 为 Apache-2.0，3B 与 72B 例外）。
- 结论：若底座声明属实，仓库 Apache-2.0 商用声明与上游许可冲突。当前不批准商用或再分发
  （准入决定，非法律定性）；研究使用须遵守适用许可。训练数据来源与授权未披露，权利链不完整。

## 输入输出契约
- 输入：排盘投影 JSON/文本（生辰、四柱、十二宫、四化、时辰经络/当令脏腑/五行偏盛预计算），
  强依赖其后端 19001 查询投影；与文墨天机文本/V16 结构化命盘不兼容，需适配层补预计算字段。
- 输出：固定 16 字段 JSON（基础4+事业/健康/婚姻/财运/大运/总览/方位分数与解析），
  子午流注为主线（倪海厦天纪），temperature 0，num_predict 4096。
- 流派与 V16 不同（天纪/子午流注 vs 三合+飞星+格局），只能作独立候选来源，不可直接融合评分。

## 硬件（作者声明 + 本机实测）
- 作者：Q4_K_M 纯CPU内存8GB起推荐16GB，显存4GB起；PC（RTX4060 8GB/32GB）可全量GPU。
- VM：4核/7.8GB内存，CPU试跑（见 trial 结果）。

## 试跑与 V16 对比
见 delivery.md。合成样例（V16 native_sample 脱敏盘，age45），同盘 V16 账本为对照。
