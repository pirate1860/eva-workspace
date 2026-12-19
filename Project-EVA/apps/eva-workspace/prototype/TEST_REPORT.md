# V0.0.7 测试记录
- JavaScript Node --check：通过。
- 静态 HTML ID 唯一性：通过。
- Playwright Chromium 启动成功，但页面导航被管理策略拒绝（ERR_BLOCKED_BY_ADMINISTRATOR）。未完成任何界面行为测试或截图，不报告通过。
- 先前同步 API 在 notebook 事件循环内启动失败，已改为独立脚本。
- 后端三套既有测试：49项回归通过。
- 真实 PG/S3、原版、Windows、麒麟、浏览器兼容性仍未验收。

## object_model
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

## persistence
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
Ran 15 tests in 0.784s

OK

```

## transfer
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
test_abort (test_transfer.Tests.test_abort) ... ok
test_corrupt_part_and_repair (test_transfer.Tests.test_corrupt_part_and_repair) ... ok
test_empty (test_transfer.Tests.test_empty) ... ok
test_existing_corrupt_blob (test_transfer.Tests.test_existing_corrupt_blob) ... ok
test_http_flow_and_range (test_transfer.Tests.test_http_flow_and_range) ... ok
test_http_other_principal (test_transfer.Tests.test_http_other_principal) ... ok
test_http_oversized_part (test_transfer.Tests.test_http_oversized_part) ... ok
test_idempotent_commit (test_transfer.Tests.test_idempotent_commit) ... ok
test_idempotent_part (test_transfer.Tests.test_idempotent_part) ... ok
test_large_stream (test_transfer.Tests.test_large_stream) ... ok
test_missing (test_transfer.Tests.test_missing) ... ok
test_out_of_order (test_transfer.Tests.test_out_of_order) ... ok
test_owner_scope (test_transfer.Tests.test_owner_scope) ... ok
test_ranges (test_transfer.Tests.test_ranges) ... ok
test_reconcile_missing_and_orphan (test_transfer.Tests.test_reconcile_missing_and_orphan) ... ok
test_resume_restart (test_transfer.Tests.test_resume_restart) ... ok
test_rollback_retry (test_transfer.Tests.test_rollback_retry) ... ok
test_whole_checksum (test_transfer.Tests.test_whole_checksum) ... ok
test_wrong_checksum (test_transfer.Tests.test_wrong_checksum) ... ok
test_wrong_size_or_number (test_transfer.Tests.test_wrong_size_or_number) ... ok

----------------------------------------------------------------------
Ran 20 tests in 1.020s

OK

```
