# V0.0.5 实际测试报告
- Python 3.13.5
- SQLite 文件数据库、真实本地文件存储、SQLAlchemy、FastAPI TestClient：已运行。
- S3：botocore Stubber，仅验证请求契约与返回内容校验。
- PostgreSQL：未运行；无服务器、客户端或驱动，未验证行锁、事务隔离、DDL 执行。
- 真实 S3、并发负载、Windows、麒麟、DEVONthink：未运行。
- 已发现并记录：存储先写后提交，数据库回滚可能留下未引用物理对象；尚未实现安全回收。实验 API 无认证，不得暴露网络。
## 新实验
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
test_api_flow (test_persistence.Tests.test_api_flow) ... ok
test_conflict (test_persistence.Tests.test_conflict) ... ok
test_corruption (test_persistence.Tests.test_corruption) ... ok
test_cross_library (test_persistence.Tests.test_cross_library) ... ok
test_duplicate (test_persistence.Tests.test_duplicate) ... ok
test_noop (test_persistence.Tests.test_noop) ... ok
test_openapi (test_persistence.Tests.test_openapi) ... ok
test_remove_restore (test_persistence.Tests.test_remove_restore) ... ok
test_replicate (test_persistence.Tests.test_replicate) ... ok
test_restart (test_persistence.Tests.test_restart) ... ok
test_restore_constraint (test_persistence.Tests.test_restore_constraint) ... ok
test_rollback_create (test_persistence.Tests.test_rollback_create) ... ok
test_s3_stub (test_persistence.Tests.test_s3_stub) ... ok
test_storage_failure (test_persistence.Tests.test_storage_failure) ... ok
test_versions (test_persistence.Tests.test_versions) ... ok

----------------------------------------------------------------------
Ran 15 tests in 0.857s

OK

```
## 上轮模型回归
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
test_cross_library_duplicate (test_model.TestModel.test_cross_library_duplicate) ... ok
test_cross_library_replicate (test_model.TestModel.test_cross_library_replicate) ... ok
test_duplicate_identity_and_content (test_model.TestModel.test_duplicate_identity_and_content) ... ok
test_identity (test_model.TestModel.test_identity) ... ok
test_immutable_history (test_model.TestModel.test_immutable_history) ... ok
test_noop_edit (test_model.TestModel.test_noop_edit) ... ok
test_remove_single (test_model.TestModel.test_remove_single) ... ok
test_replicate_idempotent (test_model.TestModel.test_replicate_idempotent) ... ok
test_restore (test_model.TestModel.test_restore) ... ok
test_restore_cross_library_rejected (test_model.TestModel.test_restore_cross_library_rejected) ... ok
test_revision_conflict (test_model.TestModel.test_revision_conflict) ... ok
test_shared_edit (test_model.TestModel.test_shared_edit) ... ok
test_shared_rename (test_model.TestModel.test_shared_rename) ... ok
test_trash_last (test_model.TestModel.test_trash_last) ... ok

----------------------------------------------------------------------
Ran 14 tests in 0.001s

OK

```
