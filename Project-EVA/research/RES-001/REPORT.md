# RES-001 官方资料研究 V0.0.3
日期：2026-12-14。状态：阶段性完成，完整手册研究阻塞。
## 基线
建议冻结 4.5 Server 为最终对标基线（2026-12-09 发布）；4.4 保留为汉化分析基线。该决定为提案，不改变 V1.0 技术架构。
## 交付统计
官方来源 18 个；官方能力/行为检查项 143 条（含历史待复测项）；上一轮候选 108 条；显式候选映射 22 条；合并证据登记 251 行（未去重，不是原子功能总数）；规格草案 3 份；测试计划 17 条，全部未运行。
## 关键影响
- 版本历史：应区分自动版本、命名版本和原始对象；策略按知识库设置；2025 官方行为说明有两分钟编辑间隔及外部编辑限制。4.5 仍需实测。
- 查询：新增独立查询语法解析器设计，统一结构化筛选与智能群组/规则的表达式基础。
- 自动化：周期调度与精确提醒分离，需持久化计划、时区、执行日志与幂等机制。
- WebDAV：列入 Server 对标功能。与 S3 存储不是同一协议，必须经业务授权层映射逻辑知识库，不能直接暴露对象桶。
- 外部索引：历史 3.8.2 行为表明复制和删除可能影响真实文件；4.5 需复测。默认使用合成样本，保护外部来源。
- 第四代及 4.5：补全 Markdown 元数据、离线图表渲染、PDF 批注、图谱交互、网页工作台和脚本/MCP。
## 阻塞
官方 4.5 手册入口可见，但 PDF 正文访问失败；未逐章解析手册、完整菜单树、全部搜索语法、规则动作、脚本字典。未运行 DEVONthink；历史说明只作为测试假设。RES-002B 汉化完整扫描仍受阻。未执行 PG/S3 集成或目标平台测试。
## 下一步
RES-003/004 公开工具研究；优先将 RES-DOC-001 核心对象研究细化为证据与测试，再实施独立数据模型实验。可并行补充完整手册，保持正式矩阵与候选登记分离。
## 证据
- O01 [官方版本对照](https://shop.devontechnologies.com/apps/devonthink/editions)：功能存在及最低授权级别；非全集
- O02 [官方第四代介绍](https://www.devontechnologies.com/apps/devonthink/new)：新增功能与架构线索
- O03 [4.5 发布公告](https://www.devontechnologies.com/blog/20261209-devonthink-45-messier)：2026-12-09 发布及编辑器增量
- O04 [厂商发布论坛公告](https://discourse.devontechnologies.com/t/devonthink-4-5-messier/88140)：WebDAV、Web 工作台、MCP、图谱增量
- O05 [手册下载页](https://www.devontechnologies.com/support/download/extras)：手册入口已发现；正文未读取
- O06 [自动版本管理](https://shop.devontechnologies.com/blog/20250603-versioning-in-devonthink)：2025-06-03；需验证4.5延续性
- O07 [命名版本](https://www.devontechnologies.com/blog/20260203-devonthink-named-versions)：2026-02-03；命名版本
- O08 [定时任务](https://www.devontechnologies.com/blog/20260623-schedule-tasks-devonthink)：2026-06-23；规则与提醒
- O09 [日期检索](https://www.devontechnologies.com/blog/20261117-search-by-date-devonthink)：2026-11-17；字段与相对日期
- O10 [用户控制](https://www.devontechnologies.com/blog/20260630-devonthink-user-control)：2026-06-30；主动启用同步和AI
- O11 [从正文检索](https://www.devontechnologies.com/blog/20260428-search-from-document-text)：2026-04-28；选中文字与词频分析
- O12 [外部索引历史文档](https://download.devontechnologies.com/download/devonthink/3.8.2/DEVONthink.help/Contents/Resources/pgs/inandout-import.html)：历史证据；不可直接认定4.5
- O13 [回收站历史说明](https://www.devontechnologies.com/blog/20220517-understanding-devonthinks-trash)：历史证据；需复测
- O14 [重复项历史说明](https://www.devontechnologies.com/blog/tuesdaytipdealingwithduplicatesindevonthink)：历史证据；需复测
- O15 [第四代帮助介绍](https://www.devontechnologies.com/blog/20250408-devonthink-4-help)：帮助索引与检索
- O16 [版本选择说明](https://www.devontechnologies.com/support/faq/what-edition-of-devonthink-should-i-buy)：Server 共享能力
- O17 [帮助助手更新](https://mail.devontechnologies.com/blog/20261020-help-assistant-devonthink)：帮助助手授权变化
- O18 [第四代正式发布](https://shop.devontechnologies.com/blog/20250626-devonthink-40-copernicus)：2025-06-26 发布
