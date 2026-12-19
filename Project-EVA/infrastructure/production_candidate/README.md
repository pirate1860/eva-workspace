# V0.2.1 Production Infrastructure Candidate
本目录是隔离的基础设施候选实验，不替换 V0.2.0 服务启动器。原工作台仍使用 SQLite/本地 CAS。不可公开部署。
## 环境准备（尚未在目标 Windows 上实测）
在有授权的独立测试环境准备 PostgreSQL、HTTPS S3 兼容服务、Python 虚拟环境；使用专门的 eva_test_* 空数据库与专用测试桶，凭据通过环境或本地凭据提供程序注入，不写入源码。
在本目录运行：
```
python -m pip install -r requirements.txt
python validate_services.py diagnose
```
设置 EVA_PG_URL（postgresql+psycopg 驱动）、EVA_S3_ENDPOINT（HTTPS）、EVA_S3_BUCKET，明确确认 EVA_CONFIRM_DISPOSABLE=YES 后：
```
python validate_services.py validate-empty-test-services
```
脚本检查数据库为空，执行 Alembic 基线迁移，使用独立随机对象前缀，验证仓储创建、引用、副本、版本及冲突。测试数据保留，不自动删除。仅在专用非生产环境执行。未验证服务商对条件 PUT 及 checksum 的兼容性。
## 本轮实际验证
Alembic 离线 SQL 生成，21张业务表与3个索引；另有 Alembic 版本表。S3 条件创建/读取校验采用 Stubber；分片提交使用 SQLite+内存 CAS。没有真正连接 PG/S3，也没有运行正式 FastAPI 服务。
## 边界
当前上传适配器最多32 MiB，内存组装、单实例锁、写对象后提交数据库；失败可能留下孤立对象，不自动删除。未实现 S3 multipart/presigned URLs、Range 流式传输、跨进程锁、备份恢复、完整服务接入、网络故障恢复。不能直接将本目录当作生产部署包。
