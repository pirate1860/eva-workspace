# V0.2.6 实际测试报告
新增12项、候选基础设施回归57项，共69项通过；历史 Core 184项未重跑，累计253项测试资产。实际 SQLite、Core 授权及本地 CAS，故障注入与 ABA 检验通过。Alembic 离线 SQL 生成通过。真实 PG/S3、Windows/麒麟、浏览器、原版未验收。环境 spreadsheet warmup 警告与 EVA 无关。

## Advanced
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
test_aba (test_advanced.Tests.test_aba) ... ok
test_atomic_rollback (test_advanced.Tests.test_atomic_rollback) ... ok
test_batch (test_advanced.Tests.test_batch) ... ok
test_content_conflict (test_advanced.Tests.test_content_conflict) ... ok
test_cross_library (test_advanced.Tests.test_cross_library) ... ok
test_named_restore (test_advanced.Tests.test_named_restore) ... ok
test_permissions (test_advanced.Tests.test_permissions) ... ok
test_replicant (test_advanced.Tests.test_replicant) ... ok
test_revocation (test_advanced.Tests.test_revocation) ... ok
test_stale (test_advanced.Tests.test_stale) ... ok
test_stale_restore (test_advanced.Tests.test_stale_restore) ... ok
test_types (test_advanced.Tests.test_types) ... ok

----------------------------------------------------------------------
Ran 12 tests in 6.642s

OK

```

## test_infrastructure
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
Ran 9 tests in 0.349s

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
Ran 16 tests in 0.406s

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
test_permission (test_index.Tests.test_permission) ... ok
test_rename_and_trash (test_index.Tests.test_rename_and_trash) ... ok

----------------------------------------------------------------------
Ran 12 tests in 13.685s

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
Ran 8 tests in 9.263s

OK

```

## test_external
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
test_edit (test_external.Tests.test_edit) ... ok
test_hardlink (test_external.Tests.test_hardlink) ... ok
test_missing (test_external.Tests.test_missing) ... ok
test_nested (test_external.Tests.test_nested) ... ok
test_offline (test_external.Tests.test_offline) ... ok
test_oversize (test_external.Tests.test_oversize) ... ok
test_permissions (test_external.Tests.test_permissions) ... ok
test_register (test_external.Tests.test_register) ... ok
test_rename (test_external.Tests.test_rename) ... ok
test_root_replacement (test_external.Tests.test_root_replacement) ... ok
test_search_unchanged (test_external.Tests.test_search_unchanged) ... ok
test_symlinks (test_external.Tests.test_symlinks) ... ok

----------------------------------------------------------------------
Ran 12 tests in 7.037s

OK

```
