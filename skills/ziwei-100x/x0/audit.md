# X0 开源审计与 V16 盘点（2027-01-01，GitHub API 实查）

## 指定项目核实
| 项目 | 许可 | 活跃 | 规模 | 结论 |
|---|---|---|---|---|
| Renhuai123/ziwei-doushu | MIT（代码） | 2027-01-01 推送，22k★ | 仓75MB；release final-edition 60分片各~620-655MB，合计38.58GB，518,400盘/8.96亿段解读 | P0数据库候选。代码/数据/课堂原话授权须分别核；先索引+一分片，禁全量解压。数据等级C（程序生成），解读段为D |
| x-haose/x-iztro | MIT | 2026-11-26，10★ | Rust+Python/Go绑定，宣称与iztro2.5.8字段级一致716,314金标 | P0格局/规则候选，保留KD-1差异登记，多引擎并存 |
| x-haose/x-ziwei | MIT | 2026-11-26，1★ | MCP服务 | 观察，不作核心依赖 |
| GuangBaoBaoZero/ziwei-analyze | MIT+DATASET-LICENSE | 2026-11-22，2★ | Python，含core/geju.py、预判验证账本 | P0反馈系统候选，提取账本/冻结/分层统计，不照搬交易逻辑 |
| DestinyLinker/MingLi-Bench | MIT | 2026-05-09，2694★ | data.json+raw 2022-2025 | P0外部评测B级，答案隔离、按人物划分、防污染，不单独决定晋升 |
| duckdb/duckdb | MIT | 活跃，44.7k★ | 本机venv实测2.0.1可用 | P0本地分析引擎采用（Parquet/DuckDB） |
| ChenneyZhuang/ziwei-study-lab | MIT（LICENSE文件实读，含上游声明） | 2026-12-13 | TS，含Similar页 | P1相似命盘借结构签名思路，自研加权相似 |
| mango91Ei/mllmm-open-source-s22-model | Apache-2.0 | 2026-12-20，1★ | GGUF权重文件在仓 | P1专用模型候选，X7前只登记不引入，未证增量不替换主模型 |
| ZHENYI-ORG/zhenyi-ziwei | MIT | 2026-10-16，9★ | JS全链路引擎 | P1规则借鉴/交叉检查 |
| thomasyuan/ziwei | MIT | 2026-11-22，0★ | TS | 观察 |
| SylarLong/iztro | MIT | 2026-12-28，4603★ | TS排盘库2.5.8基线 | 研究环境交叉验证，不作客户自主排盘 |
| interpretml/interpret | MIT | 活跃 | 可解释ML | P2储备 |
| hiyouga/LLaMA-Factory | API未返回（疑改名/限流） | — | — | P2储备，引入前再核 |
| langfuse/langfuse | NOASSERTION（混合许可须细核） | 活跃 | 观测平台 | P2储备，许可细核前不引入 |

## 安全边界（如实）
第三方仓库克隆内容触发执行风险检查：未运行/导入/构建任何第三方代码，仅以纯文本方式核读许可文件；已删除本地克隆。真实分片数据接入（解压/解析第三方数据）需用户明确批准后执行。在此之前 X1 以 C 级结构枚举样本验证管线，不冒充真实全量库。

## V16 资产盘点
- 冻结基线 V16-100X-Stable（tag v16-100x-stable，GitHub 12e0913），不修改。
- 可复用：parser（文墨原生格式/六态/来源追踪）、engine三路线、case_memory、scenario、golden/不变量测试。
- 差距：无大规模样本库、无特征稀有度、无相似检索、无反事实覆盖率、反馈账本未独立成系统——即 X1/X2/X3/X6 目标。

## 技术选型
DuckDB+Parquet（X1）；格局规则可执行谓词+破格条件（X2，x-iztro审计后适配）；加权相似+反事实删特征+断语覆盖率（X3）；反馈账本事前冻结+六指标分离（X6预览）。
