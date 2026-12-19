# V0.3.1 更新
当前行为以 CONSISTENCY_V031.md 为准：已实现终止任务显式重建、系统正文 provider 注入、索引完整性检查与回退。下文保留 V0.3.0 历史操作说明，其中旧任务无法重建及原搜索未整合的限制已改变。

# EVA System V0.3.0 本地集成候选
统一入口 server_system.py，使用 SQLite + Local CAS，31张业务表、58个 API 路径。
保留原 Core 入口。仅允许初始化不存在的专用目录：
```
python server_system.py init --data <new-directory>
python server_system.py serve --data <new-directory>
```
服务仅监听127.0.0.1，单进程。原HTML工作台仍在 /，新增 /system/* API 未接入原HTML或React。先登录，使用 Bearer 令牌；正文提取仍用 Core API，再显式提交 /system/documents/{key}/ocr 或 /index。停止所有实例后，使用 python server_system.py work-once --data <directory> --offline 执行一次任务；重新启动服务查询 /system/jobs/{key}。这不是常驻Worker；服务期间不能启动独立Worker进程。测试在同一进程调用 work_once(app)。
高级文档API支持字段定义/列表/读取、批量预演/提交、命名版本及恢复。独立 /system/search 使用 OCR 感知索引；原 /search、智能分组/规则、知识推荐仍使用原生正文。外部目录登记及扫描仅可信内部 Registry 调用，HTTP仅查询，CLI未接入白名单配置。任务状态依文档权限过滤，不公开令牌及载荷。索引任务是内部派生操作，入队权限检查通过，但不记录提交者授权快照；OCR提交时重新校验授权。无跨进程安全保证。
## 离线恢复
停止所有写入者，执行 system_backup.py backup SOURCE DEST --offline 或 restore SNAPSHOT NEW_DEST --offline。封装Core备份、系统标记及外层SHA256清单；原始外部文件不纳入备份。恢复撤销旧会话、取消未完成任务、将外部登记状态标记OFFLINE。取消的幂等任务不能直接重新入队，显式重建机制尚未实现。未完成任务不会自动重放。备份无加密/签名/操作系统锁，依赖操作员真正停止所有写入。新增表约束与衍生索引完整性尚未全面核验。
## 验收
本地测试通过，系统表名、列、主键检查；没有全量旧库迁移，不自动升级Core目录。真实 PostgreSQL/S3、React完整构建、浏览器、Windows/麒麟、并发生产安全及原版等效仍未验收。禁止公开部署。PDF解析仅可信样本。
