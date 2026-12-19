# V0.3.4 正式基础设施集成候选
统一服务支持显式注入已迁移的PG与S3适配器。旧SQLite入口保留。此候选仅限隔离测试，不是生产发布。
## 环境与步骤
需具备实际PostgreSQL、psycopg3、HTTPS S3兼容服务及独立凭据；配置 EVA_PG_URL（postgresql+psycopg，数据库名eva_test_*或eva_candidate_*）、EVA_S3_ENDPOINT、EVA_S3_BUCKET、EVA_S3_PREFIX（eva-candidate/<独立标识>）、EVA_CONFIRM_DISPOSABLE=YES。数据库与对象前缀必须专用，不能仅依赖命名判断隔离。凭据由操作员安全注入，不写入源码。
在system目录执行：
```
python production.py migrate-empty --staging <private-staging>
python production.py check --staging <private-staging>
python production.py init --staging <private-staging>
python production.py serve --staging <private-staging>
```
迁移仅空public schema；运行时检查Alembic head、表集合、列、主键及nullable，不自动建表。生产候选仍使用单进程、loopback服务，PG session advisory lock用于合作式实例排斥，连接丢失可能释放锁；没有持续锁监测或跨进程授权保证。禁止其他写入进程。显式停止服务后可执行work-once；PG自动触发器未实现。迁移与运行可使用不同受限角色，但权限脚本尚未完成。PG连接TLS策略由部署环境配置并验证，未实施正式HTTPS反向代理。
## 验收
使用独立空测试数据库和唯一S3前缀，先migrate-empty，再执行python validate_live.py；该脚本初始化合成用户与文件，测试真实HTTP/PG/S3、提取、索引和高级字段，保留测试资产。当前未运行。另有validate_pg_jobs.py用于实际PG并发领取实验；未运行。
## 限制
S3仍为32MiB整对象及本地分片暂存，非直传或真正multipart。对象写入先于数据库提交，失败可能留下孤立对象；无自动删除，尚无正式跨存储清理与备份恢复协议。旧SQLite数据迁移、真实PG约束/类型全面比对、独立Worker、自动化、连接故障防护、大文件及目标平台尚未验收。现有SQLite离线恢复工具不能用于PG/S3。REA/Craft Anything本轮未新增实际验证。
