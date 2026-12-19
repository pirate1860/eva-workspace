# V0.8.5 全量业务回归
353 Python + 19 Node = 372项通过；无已记录失败或跳过。此前76项及后续296项在同一V0.8.4快照上分模块执行。既有213个运行与研究文件逐字节一致。未重新执行研究基准、真实服务及浏览器测试。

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
Ran 10 tests in 16.435s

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
Ran 6 tests in 9.643s

OK

```

## test_integrity_v081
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
test_corrupt_object (test_integrity_v081.Integrity.test_corrupt_object) ... ok
test_malformed_payload (test_integrity_v081.Integrity.test_malformed_payload) ... ok
test_orphan_label_blocks_backup (test_integrity_v081.Integrity.test_orphan_label_blocks_backup) ... ok
test_orphan_warning (test_integrity_v081.Integrity.test_orphan_warning) ... ok
test_readonly (test_integrity_v081.Integrity.test_readonly) ... ok
test_receipt_corruption (test_integrity_v081.Integrity.test_receipt_corruption) ... ok
test_receipt_survives_edit (test_integrity_v081.Integrity.test_receipt_survives_edit) ... ok

----------------------------------------------------------------------
Ran 7 tests in 7.569s

OK

```

## test_intelligence_v2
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
test_api (test_intelligence_v2.Candidate.test_api) ... ok
test_exclusion_and_explanation (test_intelligence_v2.Candidate.test_exclusion_and_explanation) ... ok
test_noise (test_intelligence_v2.Candidate.test_noise) ... ok

----------------------------------------------------------------------
Ran 3 tests in 1.696s

OK

```

## test_knowledge_links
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
test_cross_library_and_permissions (test_knowledge_links.Links.test_cross_library_and_permissions) ... ok
test_duplicate_cross_library (test_knowledge_links.Links.test_duplicate_cross_library) ... ok
test_duplicate_vs_replicate (test_knowledge_links.Links.test_duplicate_vs_replicate) ... ok
test_links_and_backlinks (test_knowledge_links.Links.test_links_and_backlinks) ... ok
test_stale_and_restore (test_knowledge_links.Links.test_stale_and_restore) ... ok
test_trashed_target (test_knowledge_links.Links.test_trashed_target) ... ok

----------------------------------------------------------------------
Ran 6 tests in 8.437s

OK

```

## test_metadata_query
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
test_access (test_metadata_query.Metadata.test_access) ... ok
test_invalid_type (test_metadata_query.Metadata.test_invalid_type) ... ok
test_missing_and_combination (test_metadata_query.Metadata.test_missing_and_combination) ... ok
test_stale_tag_plan (test_metadata_query.Metadata.test_stale_tag_plan) ... ok
test_tag_merge (test_metadata_query.Metadata.test_tag_merge) ... ok
test_text_and_pagination (test_metadata_query.Metadata.test_text_and_pagination) ... ok
test_types (test_metadata_query.Metadata.test_types) ... ok

----------------------------------------------------------------------
Ran 7 tests in 11.681s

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
Ran 1 test in 3.248s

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
Ran 7 tests in 3.130s

OK

```

## test_reader_preview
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
test_bounds (test_reader_preview.Reader.test_bounds) ... ok
test_docx (test_reader_preview.Reader.test_docx) ... ok
test_markdown (test_reader_preview.Reader.test_markdown) ... ok
test_pdf_revision_annotation (test_reader_preview.Reader.test_pdf_revision_annotation) ... ok
test_permissions (test_reader_preview.Reader.test_permissions) ... ok
test_revision (test_reader_preview.Reader.test_revision) ... ok
test_xlsx (test_reader_preview.Reader.test_xlsx) ... ok

----------------------------------------------------------------------
Ran 7 tests in 10.926s

OK

```

## test_rule_schedule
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
test_cancel (test_rule_schedule.Schedule.test_cancel) ... ok
test_composite_manual (test_rule_schedule.Schedule.test_composite_manual) ... ok
test_delay_and_replay (test_rule_schedule.Schedule.test_delay_and_replay) ... ok
test_restore_cancels (test_rule_schedule.Schedule.test_restore_cancels) ... ok
test_revocation (test_rule_schedule.Schedule.test_revocation) ... ok
test_rollback (test_rule_schedule.Schedule.test_rollback) ... ok
test_stale (test_rule_schedule.Schedule.test_stale) ... ok

----------------------------------------------------------------------
Ran 7 tests in 10.468s

OK

```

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
Ran 8 tests in 12.787s

OK

```

## test_structured_groups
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
test_backup_restore (test_structured_groups.Structured.test_backup_restore) ... ok
test_dynamic_membership (test_structured_groups.Structured.test_dynamic_membership) ... ok
test_edit_and_legacy_guard (test_structured_groups.Structured.test_edit_and_legacy_guard) ... ok
test_invalid_saved_definition_diagnostic (test_structured_groups.Structured.test_invalid_saved_definition_diagnostic) ... ok
test_legacy (test_structured_groups.Structured.test_legacy) ... ok
test_reader (test_structured_groups.Structured.test_reader) ... ok
test_scope_and_invalid_type (test_structured_groups.Structured.test_scope_and_invalid_type) ... ok

----------------------------------------------------------------------
Ran 7 tests in 11.182s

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
Ran 14 tests in 21.335s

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
Ran 5 tests in 6.788s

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
Ran 9 tests in 0.419s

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
Ran 16 tests in 0.520s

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
Ran 12 tests in 19.930s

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
Ran 8 tests in 17.202s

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
Ran 12 tests in 9.199s

OK

```

## test_advanced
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
Ran 12 tests in 9.326s

OK

```

## test_core_workflow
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
test_full_lifecycle (test_core_workflow.CoreWorkflow.test_full_lifecycle) ... ok

----------------------------------------------------------------------
Ran 1 test in 2.109s

OK

```

## test_core_migrations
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
test_all_supported_sources (test_core_migrations.Migrations.test_all_supported_sources) ... ok

----------------------------------------------------------------------
Ran 1 test in 4.228s

OK

```

## test_pdf_engine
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
test_annotation_immutable (test_pdf_engine.PDF.test_annotation_immutable) ... ok
test_backup (test_pdf_engine.PDF.test_backup) ... ok
test_bounds (test_pdf_engine.PDF.test_bounds) ... ok
test_info_and_render (test_pdf_engine.PDF.test_info_and_render) ... ok
test_invalid_pdf (test_pdf_engine.PDF.test_invalid_pdf) ... ok
test_ocr (test_pdf_engine.PDF.test_ocr) ... ok
test_ocr_language (test_pdf_engine.PDF.test_ocr_language) ... ok
test_permissions (test_pdf_engine.PDF.test_permissions) ... ok
test_revision (test_pdf_engine.PDF.test_revision) ... ok
test_upgrade (test_pdf_engine.PDF.test_upgrade) ... ok

----------------------------------------------------------------------
Ran 10 tests in 14.566s

OK

```

## test_intelligence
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
test_classification_read_only (test_intelligence.API.test_classification_read_only) ... ok
test_cross_library (test_intelligence.API.test_cross_library) ... ok
test_edit_invalidates (test_intelligence.API.test_edit_invalidates) ... ok
test_permission (test_intelligence.API.test_permission) ... ok
test_related (test_intelligence.API.test_related) ... ok
test_rename_invalidates (test_intelligence.API.test_rename_invalidates) ... ok
test_replicant_dedup (test_intelligence.API.test_replicant_dedup) ... ok
test_source_missing (test_intelligence.API.test_source_missing) ... ok
test_trash (test_intelligence.API.test_trash) ... ok
test_chinese (test_intelligence.Math.test_chinese) ... ok
test_cosine (test_intelligence.Math.test_cosine) ... ok

----------------------------------------------------------------------
Ran 11 tests in 12.699s

OK

```

## test_smart_rules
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
test_backup (test_smart_rules.Rules.test_backup) ... ok
test_bad_action (test_smart_rules.Rules.test_bad_action) ... ok
test_edit_conflict (test_smart_rules.Rules.test_edit_conflict) ... ok
test_fabricated_preview (test_smart_rules.Rules.test_fabricated_preview) ... ok
test_move (test_smart_rules.Rules.test_move) ... ok
test_noop_match_identity_conflict (test_smart_rules.Rules.test_noop_match_identity_conflict) ... ok
test_permission_revocation (test_smart_rules.Rules.test_permission_revocation) ... ok
test_preview_and_execute (test_smart_rules.Rules.test_preview_and_execute) ... ok
test_rating (test_smart_rules.Rules.test_rating) ... ok
test_remove_tag (test_smart_rules.Rules.test_remove_tag) ... ok
test_rule_tag_cap (test_smart_rules.Rules.test_rule_tag_cap) ... ok
test_stale_preview (test_smart_rules.Rules.test_stale_preview) ... ok
test_transaction_rollback (test_smart_rules.Rules.test_transaction_rollback) ... ok
test_unknown (test_smart_rules.Rules.test_unknown) ... ok
test_upgrade (test_smart_rules.Rules.test_upgrade) ... ok

----------------------------------------------------------------------
Ran 15 tests in 18.023s

OK

```

## test_smart_groups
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
test_backup_restore (test_smart_groups.Smart.test_backup_restore) ... ok
test_create_list_detail (test_smart_groups.Smart.test_create_list_detail) ... ok
test_dynamic_tags (test_smart_groups.Smart.test_dynamic_tags) ... ok
test_edit_conflict (test_smart_groups.Smart.test_edit_conflict) ... ok
test_invalid (test_smart_groups.Smart.test_invalid) ... ok
test_no_placements (test_smart_groups.Smart.test_no_placements) ... ok
test_permissions (test_smart_groups.Smart.test_permissions) ... ok
test_shared_query (test_smart_groups.Smart.test_shared_query) ... ok
test_trash_restore (test_smart_groups.Smart.test_trash_restore) ... ok
test_unknown_body (test_smart_groups.Smart.test_unknown_body) ... ok
test_upgrade (test_smart_groups.Smart.test_upgrade) ... ok

----------------------------------------------------------------------
Ran 11 tests in 14.185s

OK

```

## test_search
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
test_chinese (test_search.API.test_chinese) ... ok
test_dedup_and_rank (test_search.API.test_dedup_and_rank) ... ok
test_edit_invalidation (test_search.API.test_edit_invalidation) ... ok
test_invalid_api (test_search.API.test_invalid_api) ... ok
test_metadata_live (test_search.API.test_metadata_live) ... ok
test_missing_and_negation (test_search.API.test_missing_and_negation) ... ok
test_permission (test_search.API.test_permission) ... ok
test_rename_invalidation (test_search.API.test_rename_invalidation) ... ok
test_trash_restore (test_search.API.test_trash_restore) ... ok
test_invalid (test_search.Query.test_invalid) ... ok
test_normalization (test_search.Query.test_normalization) ... ok
test_precedence (test_search.Query.test_precedence) ... ok
test_unknown (test_search.Query.test_unknown) ... ok

----------------------------------------------------------------------
Ran 13 tests in 12.952s

OK

```

## test_processing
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
test_cache_revision_permissions_and_migration (test_processing.API.test_cache_revision_permissions_and_migration) ... ok
test_archive_limit (test_processing.Parsing.test_archive_limit) ... ok
test_binary (test_processing.Parsing.test_binary) ... ok
test_excel (test_processing.Parsing.test_excel) ... ok
test_external (test_processing.Parsing.test_external) ... ok
test_html (test_processing.Parsing.test_html) ... ok
test_invalid_pdf (test_processing.Parsing.test_invalid_pdf) ... EOF marker not found
ok
test_pdf (test_processing.Parsing.test_pdf) ... ok
test_pdf_text (test_processing.Parsing.test_pdf_text) ... ok
test_text (test_processing.Parsing.test_text) ... ok
test_truncation (test_processing.Parsing.test_truncation) ... ok
test_word (test_processing.Parsing.test_word) ... ok
test_xml_entity (test_processing.Parsing.test_xml_entity) ... ok

----------------------------------------------------------------------
Ran 13 tests in 3.204s

OK

```

## test_foundation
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
test_audit_new_endpoints (test_foundation.Foundation.test_audit_new_endpoints) ... ok
test_backup_restore_resume (test_foundation.Foundation.test_backup_restore_resume) ... ok
test_bootstrap_rollback_retry (test_foundation.Foundation.test_bootstrap_rollback_retry) ... ok
test_corrupt_blob (test_foundation.Foundation.test_corrupt_blob) ... ok
test_invalid_document_state (test_foundation.Foundation.test_invalid_document_state) ... ok
test_inventory (test_foundation.Foundation.test_inventory) ... ok
test_legacy_adoption (test_foundation.Foundation.test_legacy_adoption) ... ok
test_missing_blob (test_foundation.Foundation.test_missing_blob) ... ok
test_no_overwrite_or_nested (test_foundation.Foundation.test_no_overwrite_or_nested) ... ok
test_schema_mismatch (test_foundation.Foundation.test_schema_mismatch) ... ok
test_tampered_backup (test_foundation.Foundation.test_tampered_backup) ... ok
test_unknown_version (test_foundation.Foundation.test_unknown_version) ... ok

----------------------------------------------------------------------
Ran 12 tests in 11.954s

OK

```

## test_integration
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
test_create_copy (test_integration.Integration.test_create_copy) ... ok
test_duplicate_initialization (test_integration.Integration.test_duplicate_initialization) ... ok
test_edit_details (test_integration.Integration.test_edit_details) ... ok
test_home_and_health (test_integration.Integration.test_home_and_health) ... ok
test_host_and_origin (test_integration.Integration.test_host_and_origin) ... ok
test_list (test_integration.Integration.test_list) ... ok
test_login_required (test_integration.Integration.test_login_required) ... ok
test_logout (test_integration.Integration.test_logout) ... ok
test_replicate_trash_restore (test_integration.Integration.test_replicate_trash_restore) ... ok
test_request_size (test_integration.Integration.test_request_size) ... ok
test_restart (test_integration.Integration.test_restart) ... ok
test_throttle (test_integration.Integration.test_throttle) ... ok
test_upload_download (test_integration.Integration.test_upload_download) ... ok

----------------------------------------------------------------------
Ran 13 tests in 17.926s

OK

```

## test_organization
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
test_backup_organization (test_organization.Organization.test_backup_organization) ... ok
test_cross_library (test_organization.Organization.test_cross_library) ... ok
test_cycle (test_organization.Organization.test_cycle) ... ok
test_hierarchy (test_organization.Organization.test_hierarchy) ... ok
test_move_existing_target (test_organization.Organization.test_move_existing_target) ... ok
test_move_last (test_organization.Organization.test_move_last) ... ok
test_personal_favorites_and_reader (test_organization.Organization.test_personal_favorites_and_reader) ... ok
test_properties (test_organization.Organization.test_properties) ... ok
test_rename_document (test_organization.Organization.test_rename_document) ... ok
test_rename_group (test_organization.Organization.test_rename_group) ... ok
test_tags (test_organization.Organization.test_tags) ... ok
test_upgrade_v1 (test_organization.Organization.test_upgrade_v1) ... ok

----------------------------------------------------------------------
Ran 12 tests in 17.196s

OK

```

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
Ran 15 tests in 0.810s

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
Ran 20 tests in 1.247s

OK

```

## security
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
test_audit_no_credentials (test_security.Tests.test_audit_no_credentials) ... ok
test_copy_two_sides (test_security.Tests.test_copy_two_sides) ... ok
test_create_group_mismatch (test_security.Tests.test_create_group_mismatch) ... ok
test_disabled (test_security.Tests.test_disabled) ... ok
test_expiration (test_security.Tests.test_expiration) ... ok
test_forged_token (test_security.Tests.test_forged_token) ... ok
test_group_visibility (test_security.Tests.test_group_visibility) ... ok
test_library_visibility (test_security.Tests.test_library_visibility) ... ok
test_login_no_cache (test_security.Tests.test_login_no_cache) ... ok
test_logout (test_security.Tests.test_logout) ... ok
test_missing_token (test_security.Tests.test_missing_token) ... ok
test_openapi_auth_contract (test_security.Tests.test_openapi_auth_contract) ... ok
test_password_and_token_storage (test_security.Tests.test_password_and_token_storage) ... ok
test_range_authorization (test_security.Tests.test_range_authorization) ... ok
test_read_permissions (test_security.Tests.test_read_permissions) ... ok
test_reader_create_denied (test_security.Tests.test_reader_create_denied) ... ok
test_reader_edit_denied (test_security.Tests.test_reader_edit_denied) ... ok
test_remove_restore_permissions (test_security.Tests.test_remove_restore_permissions) ... ok
test_replication_boundary (test_security.Tests.test_replication_boundary) ... ok
test_revoked_download (test_security.Tests.test_revoked_download) ... ok
test_revoked_grant (test_security.Tests.test_revoked_grant) ... ok
test_upload_flow (test_security.Tests.test_upload_flow) ... ok
test_upload_owner_isolation (test_security.Tests.test_upload_owner_isolation) ... ok
test_upload_revocation (test_security.Tests.test_upload_revocation) ... ok
test_wrong_password (test_security.Tests.test_wrong_password) ... ok

----------------------------------------------------------------------
Ran 25 tests in 5.832s

OK

```

## workspace_python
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
test_workspace_contract (test_contract.Contract.test_workspace_contract) ... ok
test_missing_build (test_host.Host.test_missing_build) ... ok
test_same_origin_fixture (test_host.Host.test_same_origin_fixture) ... ok

----------------------------------------------------------------------
Ran 3 tests in 1.777s

OK

```

## tests/state.test.mjs
```text
TAP version 13
# Subtest: login and authenticated navigation
ok 1 - login and authenticated navigation
  ---
  duration_ms: 22.342685
  type: 'test'
  ...
# Subtest: search count and smart group
ok 2 - search count and smart group
  ---
  duration_ms: 3.220292
  type: 'test'
  ...
# Subtest: refresh retains selection
ok 3 - refresh retains selection
  ---
  duration_ms: 1.831554
  type: 'test'
  ...
# Subtest: empty view clears private content
ok 4 - empty view clears private content
  ---
  duration_ms: 1.204474
  type: 'test'
  ...
# Subtest: save binds revision
ok 5 - save binds revision
  ---
  duration_ms: 3.19898
  type: 'test'
  ...
# Subtest: stale draft not submitted
ok 6 - stale draft not submitted
  ---
  duration_ms: 0.772925
  type: 'test'
  ...
# Subtest: late view response ignored
ok 7 - late view response ignored
  ---
  duration_ms: 1.229802
  type: 'test'
  ...
# Subtest: logout discards late private response
ok 8 - logout discards late private response
  ---
  duration_ms: 1.357632
  type: 'test'
  ...
# Subtest: 401 clears session
ok 9 - 401 clears session
  ---
  duration_ms: 1.40393
  type: 'test'
  ...
# Subtest: 403/404 error does not retain prior document
ok 10 - 403/404 error does not retain prior document
  ---
  duration_ms: 1.20112
  type: 'test'
  ...
# Subtest: API rejects external URL and redirects
ok 11 - API rejects external URL and redirects
  ---
  duration_ms: 1.353285
  type: 'test'
  ...
# Subtest: navigation cannot replace in-flight save
ok 12 - navigation cannot replace in-flight save
  ---
  duration_ms: 2.566262
  type: 'test'
  ...
# Subtest: server revision conflict is surfaced
ok 13 - server revision conflict is surfaced
  ---
  duration_ms: 1.37649
  type: 'test'
  ...
1..13
# tests 13
# suites 0
# pass 13
# fail 0
# cancelled 0
# skipped 0
# todo 0
# duration_ms 118.948366

```

## test_workspace_events.mjs
```text
TAP version 13
# Subtest: reject absolute and protocol-relative API URLs before fetch
ok 1 - reject absolute and protocol-relative API URLs before fetch
  ---
  duration_ms: 3.675366
  type: 'test'
  ...
# Subtest: session reset clears query and pending dialog state
ok 2 - session reset clears query and pending dialog state
  ---
  duration_ms: 0.932732
  type: 'test'
  ...
# Subtest: JSON response from expired session cannot update state
ok 3 - JSON response from expired session cannot update state
  ---
  duration_ms: 0.892072
  type: 'test'
  ...
# Subtest: failed library switch clears prior selection and visible document
ok 4 - failed library switch clears prior selection and visible document
  ---
  duration_ms: 3.068256
  type: 'test'
  ...
# Subtest: partial document detail failure does not commit incomplete state
ok 5 - partial document detail failure does not commit incomplete state
  ---
  duration_ms: 0.902397
  type: 'test'
  ...
# Subtest: PDF safe wrapper forwards event and prevents concurrent actions
ok 6 - PDF safe wrapper forwards event and prevents concurrent actions
  ---
  duration_ms: 0.910449
  type: 'test'
  ...
1..6
# tests 6
# suites 0
# pass 6
# fail 0
# cancelled 0
# skipped 0
# todo 0
# duration_ms 72.863512

```
