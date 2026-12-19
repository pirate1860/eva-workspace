# V0.9.10.4 最终实际测试
47项通过，2新增、45历史，419未重跑。

## test_mode_jobs_v09104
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
test_ocr_mode_dedup_and_worker (test_mode_jobs_v09104.ModeJobs.test_ocr_mode_dedup_and_worker) ... ok
test_repair_missing_projection (test_mode_jobs_v09104.ModeJobs.test_repair_missing_projection) ... ok

----------------------------------------------------------------------
Ran 2 tests in 4.891s

OK

```

## test_ocr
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
test_actual_scan_search (test_ocr.Tests.test_actual_scan_search) ... ok
test_dedup (test_ocr.Tests.test_dedup) ... ok
test_lease (test_ocr.Tests.test_lease) ... ok
test_native_priority (test_ocr.Tests.test_native_priority) ... ok
test_permission (test_ocr.Tests.test_permission) ... ok
test_revocation (test_ocr.Tests.test_revocation) ... ok
test_stale_revision (test_ocr.Tests.test_stale_revision) ... ok
test_truncated_fallback (test_ocr.Tests.test_truncated_fallback) ... ok

----------------------------------------------------------------------
Ran 8 tests in 9.614s

OK

```

## test_index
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
test_boolean_unknown (test_index.Tests.test_boolean_unknown) ... ok
test_change_between_prepare_and_commit (test_index.Tests.test_change_between_prepare_and_commit) ... ok
test_chinese_and_single_character (test_index.Tests.test_chinese_and_single_character) ... ok
test_dedup (test_index.Tests.test_dedup) ... ok
test_edit_stale (test_index.Tests.test_edit_stale) ... ok
test_fallback (test_index.Tests.test_fallback) ... ok
test_false_positive_grams (test_index.Tests.test_false_positive_grams) ... ok
test_lease_fencing (test_index.Tests.test_lease_fencing) ... ok
test_metadata_and_paging (test_index.Tests.test_metadata_and_paging) ... ok
test_normalization (test_index.Tests.test_normalization) ... ok
test_ocr_whitespace_projection (test_index.Tests.test_ocr_whitespace_projection) ... ok
test_permission (test_index.Tests.test_permission) ... ok
test_rename_and_trash (test_index.Tests.test_rename_and_trash) ... ok

----------------------------------------------------------------------
Ran 13 tests in 15.064s

OK

```

## test_automation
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
test_create_chain (test_automation.Automation.test_create_chain) ... ok
test_disabled_mode (test_automation.Automation.test_disabled_mode) ... ok
test_duplicate_and_replicate (test_automation.Automation.test_duplicate_and_replicate) ... ok
test_edit_noop_and_stale (test_automation.Automation.test_edit_noop_and_stale) ... ok
test_lifespan_worker (test_automation.Automation.test_lifespan_worker) ... ok
test_ocr_chain (test_automation.Automation.test_ocr_chain) ... ok
test_rename_and_restore (test_automation.Automation.test_rename_and_restore) ... ok
test_restart_persistence (test_automation.Automation.test_restart_persistence) ... ok
test_revocation (test_automation.Automation.test_revocation) ... ok
test_rollback (test_automation.Automation.test_rollback) ... ok

----------------------------------------------------------------------
Ran 10 tests in 14.692s

OK

```

## test_system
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
test_advanced_workflow (test_system.System.test_advanced_workflow) ... ok
test_backup_restore (test_system.System.test_backup_restore) ... ok
test_core_directory_rejected (test_system.System.test_core_directory_rejected) ... ok
test_corrupt_index_repair (test_system.System.test_corrupt_index_repair) ... ok
test_index_workflow (test_system.System.test_index_workflow) ... ok
test_integrity_orphan (test_system.System.test_integrity_orphan) ... ok
test_job_isolation (test_system.System.test_job_isolation) ... ok
test_ocr_search (test_system.System.test_ocr_search) ... ok
test_permissions (test_system.System.test_permissions) ... ok
test_rebuild_after_restore (test_system.System.test_rebuild_after_restore) ... ok
test_revoked_index_actor (test_system.System.test_revoked_index_actor) ... ok
test_schema (test_system.System.test_schema) ... ok
test_schema_tamper (test_system.System.test_schema_tamper) ... ok
test_shared_ocr_consumers (test_system.System.test_shared_ocr_consumers) ... ok

----------------------------------------------------------------------
Ran 14 tests in 21.460s

OK

```
