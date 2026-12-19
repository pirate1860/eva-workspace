# V0.2.1 实际测试报告
9项新增 unittest 通过；另有 Alembic 离线 SQL 生成、诊断命令、未授权环境启动保护检查通过。V0.2.0 的184项历史测试结果保留，本轮未重跑；原有88个应用及实验文件逐字节核对一致。不能称193项本轮实测通过。
环境：无 PostgreSQL 服务程序、psycopg 或 Docker；无 PG/S3 配置。Alembic、boto3 可用。真实服务验证未运行。S3 Stubber 不代表网络或服务兼容性；SQLite+内存 CAS 只验证适配器事务流程。环境启动警告与 EVA 测试无关。
## 9项测试原始日志
```text
Spreadsheet runtime warmup failed during python startup
Traceback (most recent call last):
  File "/tmp/tmp.QlpUkOUI9D/artifact_tool_v2-2.8.66/artifact_tool/patches/warm_spreadsheet_runtime_on_startup.py", line 26, in warm_spreadsheet_runtime_on_startup
  File "/tmp/tmp.QlpUkOUI9D/artifact_tool_v2-2.8.66/artifact_tool/spreadsheet_warmup.py", line 785, in warm_spreadsheet_runtime
  File "/tmp/tmp.QlpUkOUI9D/artifact_tool_v2-2.8.66/artifact_tool/spreadsheet_warmup.py", line 718, in _warm_feature_flows
  File "/tmp/tmp.QlpUkOUI9D/artifact_tool_v2-2.8.66/artifact_tool/spreadsheet_warmup.py", line 509, in _warm_drawing_and_image_flows
  File "/tmp/tmp.QlpUkOUI9D/artifact_tool_v2-2.8.66/artifact_tool/generated/interface/models.py", line 32861, in bring_to_front
  File "/tmp/tmp.QlpUkOUI9D/artifact_tool_v2-2.8.66/artifact_tool/rpc/remote.py", line 764, in __call__
  File "/tmp/tmp.QlpUkOUI9D/artifact_tool_v2-2.8.66/artifact_tool/rpc/client.py", line 175, in call
artifact_tool.rpc.client.RemoteError: Element ordering requires an owning element collection.
test_schema_frozen (test_infrastructure.Baseline.test_schema_frozen) ... ok
test_conditional_create (test_infrastructure.S3.test_conditional_create) ... ok
test_corruption (test_infrastructure.S3.test_corruption) ... ok
test_existing (test_infrastructure.S3.test_existing) ... ok
test_invalid_digest (test_infrastructure.S3.test_invalid_digest) ... ok
test_other_error (test_infrastructure.S3.test_other_error) ... ok
test_bad_part (test_infrastructure.TransferTests.test_bad_part) ... ok
test_commit_failure_retry (test_infrastructure.TransferTests.test_commit_failure_retry) ... ok
test_commit_replay (test_infrastructure.TransferTests.test_commit_replay) ... ok

----------------------------------------------------------------------
Ran 9 tests in 0.390s

OK

```
## 诊断
```json
{"postgres_binary": false, "psycopg": false, "alembic": true, "boto3": true, "pg_configured": false, "s3_configured": false}

```
