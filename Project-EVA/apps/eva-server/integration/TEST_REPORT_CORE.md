# V0.2.0 实际测试报告

184项 unittest 通过（182项历史、2项新增；迁移测试包含6个子场景）。真实 Chromium 启动成功但页面访问被 ERR_BLOCKED_BY_ADMINISTRATOR 拒绝，端到端浏览器测试未通过环境门槛，不计入184项。Node语法通过。环境 spreadsheet warmup 警告与 EVA 无关。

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
Ran 1 test in 1.813s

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
Ran 1 test in 3.319s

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
Ran 10 tests in 12.843s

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
Ran 11 tests in 10.373s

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
test_permission_revocation (test_smart_rules.Rules.test_permission_revocation) ... ok
test_preview_and_execute (test_smart_rules.Rules.test_preview_and_execute) ... ok
test_rating (test_smart_rules.Rules.test_rating) ... ok
test_remove_tag (test_smart_rules.Rules.test_remove_tag) ... ok
test_stale_preview (test_smart_rules.Rules.test_stale_preview) ... ok
test_transaction_rollback (test_smart_rules.Rules.test_transaction_rollback) ... ok
test_unknown (test_smart_rules.Rules.test_unknown) ... ok
test_upgrade (test_smart_rules.Rules.test_upgrade) ... ok

----------------------------------------------------------------------
Ran 13 tests in 14.628s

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
Ran 11 tests in 13.279s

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
Ran 13 tests in 10.265s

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
Ran 13 tests in 2.035s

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
Ran 12 tests in 9.289s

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
Ran 13 tests in 14.489s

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
Ran 12 tests in 14.776s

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
Ran 15 tests in 0.907s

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
Ran 20 tests in 1.414s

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
Ran 25 tests in 6.115s

OK

```

## Browser attempt (blocked)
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
Traceback (most recent call last):
  File [35m"/mnt/data/EVA_V020/Project-EVA/apps/eva-server/integration/test_browser_core.py"[0m, line [35m58[0m, in [35m<module>[0m
    if __name__=="__main__":[31mmain[0m[1;31m()[0m
                            [31m~~~~[0m[1;31m^^[0m
  File [35m"/mnt/data/EVA_V020/Project-EVA/apps/eva-server/integration/test_browser_core.py"[0m, line [35m24[0m, in [35mmain[0m
    [31mpage.goto[0m[1;31m(f"http://127.0.0.1:{port}/")[0m
    [31m~~~~~~~~~[0m[1;31m^^^^^^^^^^^^^^^^^^^^^^^^^^^^^[0m
  File [35m"/opt/pyvenv/lib/python3.13/site-packages/playwright/sync_api/_generated.py"[0m, line [35m9050[0m, in [35mgoto[0m
    [31mself._sync[0m[1;31m([0m
    [31m~~~~~~~~~~[0m[1;31m^[0m
        [1;31mself._impl_obj.goto([0m
        [1;31m^^^^^^^^^^^^^^^^^^^^[0m
            [1;31murl=url, timeout=timeout, waitUntil=wait_until, referer=referer[0m
            [1;31m^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^[0m
        [1;31m)[0m
        [1;31m^[0m
    [1;31m)[0m
    [1;31m^[0m
  File [35m"/opt/pyvenv/lib/python3.13/site-packages/playwright/_impl/_sync_base.py"[0m, line [35m115[0m, in [35m_sync[0m
    return [31mtask.result[0m[1;31m()[0m
           [31m~~~~~~~~~~~[0m[1;31m^^[0m
  File [35m"/opt/pyvenv/lib/python3.13/site-packages/playwright/_impl/_page.py"[0m, line [35m552[0m, in [35mgoto[0m
    return [1;31mawait self._main_frame.goto(**locals_to_params(locals()))[0m
           [1;31m^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^[0m
  File [35m"/opt/pyvenv/lib/python3.13/site-packages/playwright/_impl/_frame.py"[0m, line [35m153[0m, in [35mgoto[0m
    await self._channel.send(
        "goto", self._navigation_timeout, locals_to_params(locals())
    )
  File [35m"/opt/pyvenv/lib/python3.13/site-packages/playwright/_impl/_connection.py"[0m, line [35m69[0m, in [35msend[0m
    return [1;31mawait self._connection.wrap_api_call([0m
           [1;31m^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^[0m
    ...<3 lines>...
    [1;31m)[0m
    [1;31m^[0m
  File [35m"/opt/pyvenv/lib/python3.13/site-packages/playwright/_impl/_connection.py"[0m, line [35m559[0m, in [35mwrap_api_call[0m
    raise rewrite_error(error, f"{parsed_st['apiName']}: {error}") from None
[1;35mplaywright._impl._errors.Error[0m: [35mPage.goto: net::ERR_BLOCKED_BY_ADMINISTRATOR at http://127.0.0.1:39231/
Call log:
  - navigating to "http://127.0.0.1:39231/", waiting until "load"
[0m

```
