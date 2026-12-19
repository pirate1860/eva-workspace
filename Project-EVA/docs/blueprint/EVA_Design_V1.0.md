# Project EVA 智能知识管理系统
## 总体设计蓝图 V1.0（讨论稿）
**日期：2026-12-14 | 状态：待技术验证 | 产品基准：DEVONthink 4 Server**

> 以 DEVONthink 的完整功能等效为第一阶段目标，以 FastAPI、PostgreSQL 和 S3 兼容存储为底座，以浏览器为统一工作台，以 AI 辅助研究和规格驱动开发为方法。

本文汇总此前的产品目标、平台选择、技术偏好、对象存储需求及研发工具讨论。首选方案不等于已经完成技术验证；所有未验证的组件和算法均保留调整空间。

## 01 产品定位与范围
EVA 是自主实现的私有化知识管理系统，而非 DEVONthink 专有代码的移植。第一层目标是完整可观察功能和行为等效；第二层是 B/S 架构升级、跨平台访问和集中存储；第三层是中文知识处理、AI、协作、国产化及远程访问等自主创新。

产品参考平台为 macOS 上的 DEVONthink 4 Server；主要服务端为 Windows x86-64；主要客户端为银河麒麟 ARM64 和 Windows 浏览器，macOS 浏览器兼容作为扩展目标。开发电脑可以是 Mac 或 Windows，运行平台和开发平台不必相同。暂按 64 位 Windows 和 ARM64 麒麟桌面系统规划，具体版本待确认。

功能复刻包括界面、操作习惯、功能、行为、性能及可靠性；不复制原版专有源代码、商标或未经授权的资源。对于 AppleScript、Quick Look、系统级快捷键等平台专属功能，记录等效替代方案和不可消除差异。

## 02 十二项设计原则
1. 完整功能等效：不因实现难度任意删减范围。
2. B/S 优先：避免为各平台重复开发完整客户端。
3. 私有化部署：基础功能无强制互联网依赖。
4. 数据自主可控：原始文件可导出，知识库可迁移。
5. API First：核心业务由统一、版本化接口提供。
6. FastAPI 优先：利用已有 Python/FastAPI 基础。
7. PostgreSQL 优先：统一业务数据、检索、关系和任务状态。
8. S3 兼容存储：支持大文件和存储独立扩展，不绑定厂商。
9. 模块化单体：先明确模块边界，不提前拆分微服务。
10. AI 原生但非强制：关闭生成式 AI 不影响基础知识管理。
11. 规格驱动：研究证据、规格、实现与测试一一对应。
12. 渐进扩展：单机、局域网、跨网和增强桌面模式共享核心。

## 03 架构选择与总体架构
不建议先完整开发 macOS 原生应用再移植。原生 Qt 客户端具有本地集成和断网优势，但双平台适配成本高。纯 B/S 降低开发部署成本，浏览器本地访问受限；推荐 B/S 为主、可选 Agent 的混合架构，先实现纯 B/S，再按需扩展。

![总体架构](assets/architecture.svg)

浏览器通过 HTTPS/反向代理访问静态工作台和 FastAPI。API 处理认证、授权及业务请求；独立 Worker 处理 OCR、索引、解析、AI、规则等耗时任务。API 和 Worker 均通过受控接口访问 PostgreSQL 与对象存储。大文件经授权后走对象存储数据通道，不经过 Python 业务进程。初期可同机部署，后期允许存储和计算独立扩容。

## 04 产品组件
| 组件 | 职责 |
|---|---|
| EVA Workspace | 桌面式 Web 工作台、编辑、预览、检索 |
| EVA Server | 统一 API、核心业务、权限和任务管理 |
| EVA Intelligence | OCR、相似文档、分类、搜索、AI |
| EVA Storage | 存储适配、CAS、版本内容、传输 |
| EVA Agent | 可选本地索引、文件监听、WPS 联动 |
| EVA Console | 系统设置、用户、备份、监控、审计 |

上述是逻辑模块，而非六套必需独立服务。初期采用一个后端代码工程，API 与 Worker 独立进程。

## 05 工作台与交互
![工作台概念图](assets/workspace.svg)

界面采用全局菜单栏、快捷工具栏、左侧知识库导航树、中间虚拟化文档列表、内容工作区、右侧检查器。支持可调整面板、标签页、保存布局、快捷键、上下文菜单、拖拽、批量操作及状态反馈。检查器包含信息、标签、See Also、Classify、AI 等。界面图仅为概念示意，不是运行截图。应采用自主视觉资产，保持工作流程等效。

## 06 顶层功能地图（28 个子系统）
| 类别 | 编号 | 子系统 |
|---|---|---|
| 核心基础设施 | 01 | 知识库管理 |
| 核心基础设施 | 02 | 文档对象管理 |
| 核心基础设施 | 03 | 对象存储管理 |
| 核心基础设施 | 04 | 外部文件索引 |
| 核心基础设施 | 05 | 元数据管理 |
| 核心基础设施 | 06 | 数据完整性与恢复 |
| 核心基础设施 | 07 | 文件传输管理 |
| 文档管理 | 08 | 导入与导出 |
| 文档管理 | 09 | 分组与多位置引用 |
| 文档管理 | 10 | 标签管理 |
| 文档管理 | 11 | 文档预览与编辑 |
| 文档管理 | 12 | PDF 阅读与批注 |
| 文档管理 | 13 | OCR 与内容提取 |
| 文档管理 | 14 | 版本历史管理 |
| 知识智能 | 15 | 全文搜索 |
| 知识智能 | 16 | See Also 相关文档 |
| 知识智能 | 17 | Classify 智能分类 |
| 知识智能 | 18 | 双向链接与知识图谱 |
| 知识智能 | 19 | AI 助手与 MCP |
| 知识智能 | 20 | 重复检测与内容分析 |
| 自动化与集成 | 21 | Smart Groups 智能群组 |
| 自动化与集成 | 22 | Smart Rules 智能规则 |
| 自动化与集成 | 23 | 批处理与脚本 |
| 自动化与集成 | 24 | 网页捕获与订阅、邮件归档 |
| 自动化与集成 | 25 | 外部应用及 Agent 集成 |
| 系统管理 | 26 | 用户、权限与安全 |
| 系统管理 | 27 | 同步、备份与服务器管理 |
| 系统管理 | 28 | 界面与交互系统 |

这是一级分类，不是已经验证的完整原子功能清单。原版菜单、设置、异常提示、低频功能、版本差异等均须逐项补全。

## 07 核心数据模型
![核心数据模型](assets/data-model.svg)

推荐一个 PostgreSQL 物理业务数据库包含多个逻辑知识库，通过 knowledge_base_id 及权限约束隔离。知识库应支持独立导出、导入和恢复。

| 对象 | 职责 |
|---|---|
| Knowledge Base | 逻辑知识库与隔离边界 |
| Document | 稳定 UUID、逻辑文档身份 |
| Group / Placement | 分组及多位置引用，避免单一父目录限制 |
| Metadata / Tag | 内置属性、自定义属性、层级标签 |
| Version | 内容版本及时间线 |
| Storage Object | 二进制内容、哈希、大小、存储位置 |
| Relation | 文档链接、反向链接及知识关系 |
| External Source | 外部索引路径、来源与可用状态 |

Replicate：同一文档多个位置，修改共享。Duplicate：不同文档身份，可以共享不可变内容对象。Version：同一文档的不同内容版本。Deduplication：相同内容共享物理存储，不能绕过权限。Index：引用外部文件，不强制导入对象存储。需验证分组复用、循环防护、删除最后位置、跨库移动、回收站和链接持久性等原版行为。

建议关系表包括 knowledge_bases、documents、groups、placements、tags、document_tags、relations、versions、storage_objects、external_sources、smart_groups、smart_rules、jobs、permissions、audit_logs。该列表是候选逻辑设计，尚非最终 DDL。

## 08 三大基础设施与技术选型
| 层级 | 技术 | 状态 |
|---|---|---|
| 总体架构 | B/S + Optional Agent | 首选 |
| 工程架构 | 模块化单体 | 首选 |
| 后端 | Python + FastAPI + Uvicorn | 首选 |
| API 数据模型 | Pydantic / OpenAPI | 候选 |
| 数据访问 | SQLAlchemy 2.x + Psycopg 3 | 候选 |
| 数据迁移 | Alembic | 候选 |
| 主数据库 | PostgreSQL | 首选 |
| 全文搜索 | PostgreSQL FTS + GIN | 首选候选 |
| 模糊搜索 | pg_trgm | 候选 |
| 中文分词 | Python 预分词（如 jieba） | 待实验 |
| 向量搜索 | pgvector | 首选候选 |
| 文件存储 | S3 + CAS + Local Backend | 首选架构 |
| 对象存储产品 | MinIO AIStor / RustFS / SeaweedFS | 待验证 |
| 存储 SDK | boto3 | 候选 |
| 后台任务 | PostgreSQL 持久化队列 + Python Worker | 首选候选 |
| 前端 | React + TypeScript + Vite | 首选候选 |
| UI / 状态 | Ant Design、自定义组件、Zustand | 候选 |
| 大列表 | TanStack Virtual | 候选 |
| PDF | PDF.js、pypdf、pypdfium2 | 候选 |
| OCR | PaddleOCR / Tesseract | 候选 |
| 富文本 / Markdown | Tiptap / CodeMirror | 候选 |
| 图谱 | Cytoscape.js | 候选 |
| Office / WPS | 在线编辑器或 Agent | 待验证 |
| 本地 AI | llama.cpp / Ollama / sentence-transformers | 候选 |
| 网关 | Caddy / Nginx | 待验证 |
| 网络接入 | HTTPS + 授权 VPN | 候选 |
| 本地助手 | Python / Rust | 后期验证 |
| 测试 | pytest + Playwright | 首选候选 |
| 版本控制 | Git | 首选 |

FastAPI 负责业务与授权；PostgreSQL 管元数据、检索、知识关系与持久化状态；S3 管原始文件、版本文件及预览。避免初期引入非必要 Redis、Elasticsearch、Neo4j、Kafka、Kubernetes 等组件。保留替换接口，在实测瓶颈出现时再扩展。

## 09 文档生命周期
![文档生命周期](assets/lifecycle.svg)

获取文件（上传、导入、索引、网页捕获）→ 暂存、类型和安全校验 → SHA-256 校验及去重 → 文档登记、初始版本和位置 → 后台提取文本、OCR 和预览 → 全文及向量索引 → 智能分析 → 规则执行 → 工作台阅读、编辑和批注。不同处理任务可按依赖并行执行；支持状态查询、失败重试、取消、重新处理与版本更新。外部索引采用独立流程，记录文件变化和失联状态。

## 10 知识智能与自动化
四层智能体系：
- 确定性：全文检索、元数据、规则、链接关系。
- 统计：TF-IDF、词项相似度、分类模型。
- 语义：Embedding、向量搜索、混合召回和重排。
- 生成式：LLM、RAG、AI 助手、MCP，默认可关闭。

See Also 和 Classify 不应简单等同于向量检索或 LLM 调用。通过受控语料研究标题、正文、长度、标签、分组、语言及增量更新对结果的影响；定义可复现的排序与分类验收指标。中文检索需重点验证专业术语、混合语言、短语、邻近匹配、高亮及 OCR 错字。Smart Groups 保存结构化查询表达式，编译为参数化查询；Smart Rules 由触发器、条件、动作、执行上下文与日志组成，具备幂等、重试和循环触发防护。后台任务采用持久化任务表、租约、失败重试等机制，CPU 密集任务不阻塞 API。

## 11 存储与大文件传输
![控制平面和数据平面](assets/transfer.svg)

存储后端通过统一 EVA Storage 接口提供 put/get/delete、范围读取、签名、分片上传等能力。支持 S3 和本地文件系统，避免业务层直接绑定特定 SDK 或厂商。

原始文件建议以不可变对象保存，采用 SHA-256 内容寻址，例如 objects/sha256/ab/cd/完整哈希。PostgreSQL 保存 storage_objects 映射，包括 id、sha256、bucket、object_key、size_bytes、mime_type、storage_backend、status、created_at 等。

EVA Transfer 负责分片上传、上传及下载断点续传、并发分片、HTTP Range、任务进度、速率控制、失败重试、完整性校验、签名链接、未完成分片清理和跨网访问审计。PDF 按需读取取决于文件结构及阅读器实现；对象存储无法突破网络物理带宽。

上传流程建议：认证授权 → 创建待提交上传任务 → 签发短期分片授权 → 客户端传输 → 服务端验证完整性 → 提交文档版本与对象引用 → 异步索引。PG 与 S3 不存在天然统一事务，需要暂存、补偿、孤立对象回收、引用检查及协调备份。不得把 multipart ETag 当作 SHA-256 校验值。对象访问签名需最小权限和短时有效，客户端不持有长期密钥；配置可信 HTTPS、可达端点、CORS 和 Range 转发。

MinIO 作为技术参考及候选而非不可替换依赖；具体社区版维护状态、AIStor 授权、替代产品的 Windows 生产支持及兼容性需在锁定版本前重新核验。

## 12 部署、安全与可靠性
| 模式 | 说明 |
|---|---|
| 单机 | Windows 同机运行核心服务，通过 localhost 访问 |
| 局域网 | Windows 主机提供集中服务，麒麟及其他浏览器访问 |
| 跨局域网 | 通过获准的 VPN/安全网络接入访问，可独立部署存储 |
| 增强桌面 | Web 工作台 + 可选本地 Agent，实现系统集成 |
| 团队 | 共享或独立知识库、多账户权限和并发控制 |

内网也应实施认证、最小权限、HTTPS、审计、备份恢复和安全更新。数据库、存储管理端口及内部 API 不直接暴露公网。跨网连接必须符合单位安全制度，不能用 VPN 绕过隔离要求。外部文件索引需限定允许路径并防止路径穿越；文件解析应隔离执行，限制资源。对敏感文件考虑签名链接泄漏、权限撤销及下载审计。备份需覆盖 PG 和对象内容的一致恢复点，并进行实际恢复演练。RPO、RTO、并发量、硬件资源及保留策略待确认。

## 13 研发工具与研究方法
![研究与开发流程](assets/research.svg)

| 工具 | 用途 | 优先级 |
|---|---|---|
| devonthink4-zh | 语言资源、术语、菜单与低频功能线索 | P0 |
| Craft Anything | 界面与行为观察、独立重建及对照检查 | P0 |
| REA | 许可允许范围内的专项机制研究 | P1 |
| 官方文档及原版软件 | 功能依据、实际操作及对照实验 | P0 |

语言资源条数不等于功能数；工具无法保证还原完整专有算法。以公开资料和黑盒测试为主，深度研究前核查许可、适用法律及授权。研究资料与产品实现隔离，不直接混入未经授权的资源。工具不作为运行时依赖。三个工具尚未真实联调验证。

标准流程：固定基准版本 → 收集证据 → 建立原子功能清单 → 编写行为规格 → 独立实现 → 自动化对照与回归测试 → 验收。以 Smart Rules 为候选首个研究实验，以导入、多位置引用和版本为核心数据模型实验。

## 14 工程组织
~~~text
Project-EVA/
├── AGENTS.md
├── README.md
├── research/
│   ├── official-docs/
│   ├── localization/
│   ├── behavior/
│   ├── rea-evidence/
│   ├── craft-captures/
│   └── experiments/
├── specs/
│   ├── product/
│   ├── features/
│   ├── behavior/
│   ├── ui-ux/
│   ├── data-model/
│   ├── api/
│   └── architecture/
├── apps/
│   ├── eva-server/
│   │   ├── app/
│   │   ├── modules/
│   │   ├── workers/
│   │   └── migrations/
│   ├── eva-workspace/
│   │   ├── src/
│   │   └── tests/
│   └── eva-agent/
├── infrastructure/
│   ├── postgresql/
│   ├── object-storage/
│   ├── reverse-proxy/
│   └── deployment/
├── validation/
│   ├── fixtures/
│   ├── parity-tests/
│   ├── integration-tests/
│   ├── performance-tests/
│   └── security-tests/
├── tools/
├── scripts/
└── docs/
~~~
AGENTS.md 规定 AI 编程代理的模块边界、代码风格、数据安全、测试及变更规范。研究资料按授权设置独立访问边界。

## 15 研发路线图
![研发路线图](assets/roadmap.svg)

| 阶段 | 内容 | 交付物 |
|---|---|---|
| 00 | 研究准备、工具及平台技术可行性 | 可行性报告 |
| 01 | 完整产品解构、菜单及行为规格 | 产品规格与功能矩阵 |
| 02 | 基础架构、数据模型、存储、权限 | EVA Foundation |
| 03 | 文档导入、索引、分组、复用、预览闭环 | 文档管理模块 |
| 04 | 完整 Web 工作台及编辑交互 | EVA Workspace |
| 05 | 搜索、相关文档、分类及知识图谱 | 智能引擎 |
| 06 | 智能规则、智能群组、OCR、版本 | 自动化及文档处理 |
| 07 | Agent、WPS、跨网及文件传输 | 集成层 |
| 08 | 完整功能一致性、性能、安全验收 | 功能等效发行版 |
| 09 | 中文、协作、AI 工作流等自主创新 | EVA Beyond |

此路线是完整目标下的分阶段开发，不代表放弃后续功能。依赖模块可按实际研究结果调整顺序。

## 16 功能追踪与验收
| 功能编号 | 名称 | 研究 | 实现 | 对照验收 |
|---|---|---|---|---|
| KB-001 | 创建知识库 | 待 | 待 | 待 |
| DOC-001 | 导入文件 | 待 | 待 | 待 |
| DOC-002 | 外部索引 | 待 | 待 | 待 |
| DOC-003 | Replicate | 待 | 待 | 待 |
| DOC-004 | Duplicate | 待 | 待 | 待 |
| SEARCH-001 | 全文检索 | 待 | 待 | 待 |
| INT-001 | See Also | 待 | 待 | 待 |
| INT-002 | Classify | 待 | 待 | 待 |
| AUTO-001 | Smart Groups | 待 | 待 | 待 |
| AUTO-002 | Smart Rules | 待 | 待 | 待 |

每项原子功能须记录基准版本、证据、前置条件、输入、操作、状态变化、输出、错误、权限、依赖、测试和差异。验收六维：功能、行为、交互、性能、安全可靠性、平台兼容性。未实现或不能等效的功能明确标记，不把界面相似当作功能完成。

## 17 三项先行验证实验
**A：产品研究。** 固定 DEVONthink 版本，验证三个工具的实际能力，以 Smart Rules 形成一份可执行规格和对照用例。

**B：核心数据模型。** 用 FastAPI + PostgreSQL + S3 实现导入、Replicate、Duplicate、版本、删除恢复、校验、故障补偿；验证逻辑身份和物理文件解耦。

**C：真实部署与跨网。** Windows 运行后端，麒麟 ARM64 浏览器实际访问，验证大文件分片、断点恢复、PDF Range、权限、中文输入和高分屏。测试指标和文件规模根据真实硬件设定，不能以理论评分代替实测。

## 18 风险与待决策事项
| 风险 | 处置 |
|---|---|
| 原版功能遗漏 | 多来源研究、逐项追踪、边缘行为测试 |
| 数据模型错误 | 优先验证对象、位置、版本及删除语义 |
| PG/S3 数据不一致 | 暂存、补偿、恢复点、引用安全回收 |
| 中文检索及分类效果不足 | 建立受控语料与可复现评测 |
| AI 代码质量失控 | 规格约束、人工审查、持续测试 |
| 备份不可恢复 | 故障注入及恢复演练 |
| 浏览器本地集成不足 | 可选 Agent，明确纯 Web 边界 |
| 跨网安全 | 授权网络、HTTPS、审计与最小权限 |
| 组件许可与维护风险 | 选型前复核授权、版本和生产支持 |
| 麒麟浏览器兼容性 | 真机测试及最低版本基线 |

待明确：DEVONthink 具体小版本、麒麟版本和浏览器、Windows 硬件及运行环境、数据规模和最大文件、网络拓扑与带宽、使用人数、是否允许 Linux 虚拟机、对象存储产品、中文搜索算法、前端选型、备份目标、安全与合规要求。当前没有真机性能测试或工具联调结果。

## 19 设计基线与下一步
当前首选：DEVONthink 4 Server 产品基准；macOS 研究；Windows x86-64 服务端；麒麟 ARM64/Windows 浏览器；B/S + 可选 Agent；FastAPI + PostgreSQL + S3/CAS + 本地存储适配；模块化单体；私有化部署；AI 辅助研究、规格驱动、独立实现、全功能对照验收。

下一步形成三份正式工程文档：《Project EVA 产品总体需求规格说明书》《DEVONthink 完整功能追踪矩阵》《Project EVA 系统架构设计说明书》。先完成三项先行实验，再锁定具体依赖和版本。

## 20 参考入口
以下是此前讨论的研究入口，保存时未重新联网核验版本或许可证。
- [DEVONthink 官方产品页](https://www.devontechnologies.com/apps/devonthink)
- [devonthink4-zh](https://github.com/xbxpower/devonthink4-zh)
- [REA](https://github.com/morluto/rea)
- [Craft Anything](https://github.com/storytold/craft-anything)
- [FastAPI](https://fastapi.tiangolo.com/)
- [PostgreSQL](https://www.postgresql.org/docs/)
- [pgvector](https://github.com/pgvector/pgvector)
- [MinIO](https://github.com/minio/minio)
- [RustFS](https://github.com/rustfs/rustfs)
- [SeaweedFS](https://github.com/seaweedfs/seaweedfs)
- [S3 API](https://docs.aws.amazon.com/AmazonS3/latest/API/Welcome.html)

---
Project EVA · V1.0 讨论稿 · 本地归档版
