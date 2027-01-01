# V11.1 接口说明（低成本预留）
## 命盘输入结构
{source:"文墨天机文本", gender, five_element_bureau, ming_gong, shen_gong,
 palaces:[{name, branch, major_stars:[{name,brightness,transform}], minor_stars, self_transform, decade_range, annual_years}],
 birth_transforms:{lu,quan,ke,ji}, completeness:{missing:[], degraded_conclusions:[]}}
文本输入始终可用；结构化为可选增强，缺失字段标记不补造。
## 推演/表达分离
raw_chart → backend_conclusions[{claim, support, oppose, uncertainty}] → client_expression → actions[{action, condition, verify}]
## 反馈格式
{report_id, claim_ref, verdict: 符合实际|部分符合|明显错误|表达空泛|建议有价值|建议无价值|暂时无法验证, note, original_conclusion_snapshot}
默认不存储真实客户隐私；授权后仅本地积累。
## 100X 兼容
V12 结构化/程序化规则/本地检索、V13 多流派、V14 案例记忆、V15 情境推演、V16 整合，均以本接口为输入输出边界，稳定版不被实验分支直接改写。
