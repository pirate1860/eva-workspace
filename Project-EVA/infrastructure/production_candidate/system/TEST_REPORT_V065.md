# V0.6.5 实际测试报告
本轮67项通过（8新增、59历史回归），累计352业务测试资产，其余285项未重跑。新增覆盖超过旧容量的导入、重复提交、缺失及损坏分片、失败回滚重试、会话所有权、恢复后收据、重复会话、分块导出校验。Node语法检查通过，真实浏览器未执行。128MiB为配置上限而非实测吞吐；真实PG/S3、React、目标平台、原版与研究工具未验收。Spreadsheet warmup警告与EVA无关。

## test_staged_exchange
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
test_corrupt_part (test_staged_exchange.Staged.test_corrupt_part) ... ok
test_duplicate_session_rejected (test_staged_exchange.Staged.test_duplicate_session_rejected) ... ok
test_large_batch_and_replay (test_staged_exchange.Staged.test_large_batch_and_replay) ... ok
test_missing_parts_atomic (test_staged_exchange.Staged.test_missing_parts_atomic) ... ok
test_restore_receipt (test_staged_exchange.Staged.test_restore_receipt) ... ok
test_rollback_and_retry (test_staged_exchange.Staged.test_rollback_and_retry) ... ok
test_session_ownership (test_staged_exchange.Staged.test_session_ownership) ... ok
test_stream_export (test_staged_exchange.Staged.test_stream_export) ... ok

----------------------------------------------------------------------
Ran 8 tests in 10.613s

OK

```

## test_bulk_exchange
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
test_checksum (test_bulk_exchange.Exchange.test_checksum) ... ok
test_limit (test_bulk_exchange.Exchange.test_limit) ... ok
test_nested_import_export (test_bulk_exchange.Exchange.test_nested_import_export) ... ok
test_permissions (test_bulk_exchange.Exchange.test_permissions) ... ok
test_reject_unsafe_and_collision (test_bulk_exchange.Exchange.test_reject_unsafe_and_collision) ... ok
test_rollback (test_bulk_exchange.Exchange.test_rollback) ... ok

----------------------------------------------------------------------
Ran 6 tests in 7.449s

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
Ran 14 tests in 21.933s

OK

```

## test_preview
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
test_full_product_workflow (test_preview.Preview.test_full_product_workflow) ... ok

----------------------------------------------------------------------
Ran 1 test in 2.284s

OK

```

## test_workspace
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
test_job_listing (test_workspace.Workspace.test_job_listing) ... ok
test_job_permissions (test_workspace.Workspace.test_job_permissions) ... ok
test_served_workspace (test_workspace.Workspace.test_served_workspace) ... ok
test_static_ids (test_workspace.Workspace.test_static_ids) ... ok
test_workspace_advanced_contract (test_workspace.Workspace.test_workspace_advanced_contract) ... ok

----------------------------------------------------------------------
Ran 5 tests in 7.133s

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
Ran 10 tests in 13.630s

OK

```

## test_production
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
test_actual_unified_injected_components (test_production.Tests.test_actual_unified_injected_components) ... ok
test_config (test_production.Tests.test_config) ... ok
test_init_rollback_on_store_failure (test_production.Tests.test_init_rollback_on_store_failure) ... ok
test_lock_busy (test_production.Tests.test_lock_busy) ... ok
test_lock_release (test_production.Tests.test_lock_release) ... ok
test_non_pg_gate_rejected (test_production.Tests.test_non_pg_gate_rejected) ... ok
test_staged_upload_and_replay (test_production.Tests.test_staged_upload_and_replay) ... ok

----------------------------------------------------------------------
Ran 7 tests in 2.573s

OK

```

## test_jobs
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
test_atomic_effect_rollback (test_jobs.Tests.test_atomic_effect_rollback) ... ok
test_cancel (test_jobs.Tests.test_cancel) ... ok
test_concurrent_claim (test_jobs.Tests.test_concurrent_claim) ... ok
test_concurrent_enqueue (test_jobs.Tests.test_concurrent_enqueue) ... ok
test_dedup (test_jobs.Tests.test_dedup) ... ok
test_exhaustion (test_jobs.Tests.test_exhaustion) ... ok
test_heartbeat (test_jobs.Tests.test_heartbeat) ... ok
test_kind_filter (test_jobs.Tests.test_kind_filter) ... ok
test_lease_recovery_fencing (test_jobs.Tests.test_lease_recovery_fencing) ... ok
test_payload_bound (test_jobs.Tests.test_payload_bound) ... ok
test_permanent (test_jobs.Tests.test_permanent) ... ok
test_priority_delay (test_jobs.Tests.test_priority_delay) ... ok
test_retry (test_jobs.Tests.test_retry) ... ok
test_success_persistence (test_jobs.Tests.test_success_persistence) ... ok
test_worker (test_jobs.Tests.test_worker) ... ok
test_worker_failure (test_jobs.Tests.test_worker_failure) ... ok

----------------------------------------------------------------------
Ran 16 tests in 0.398s

OK

```
