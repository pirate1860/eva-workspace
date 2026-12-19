# V0.3.2 实际测试报告
本轮117项通过（10新增、107历史回归），累计293项测试资产。其余176项历史测试本轮未重跑。真实英文扫描PDF自动链、事务回滚、版本变化、重复保存、权限撤销、持久队列恢复、同进程Worker生命周期、默认关闭、重命名/历史恢复、复制/多位置引用测试通过。历史恢复触发绑定旧修订问题在测试中发现并修复。未实测PG/S3、React浏览器、目标平台、中文OCR、周期调度、自动规则执行。环境 spreadsheet warmup 警告与EVA无关。

## Automation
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
Ran 10 tests in 12.528s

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
Ran 14 tests in 22.326s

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
Ran 13 tests in 15.033s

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
Ran 1 test in 1.910s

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
Ran 12 tests in 14.862s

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
Ran 13 tests in 10.401s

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
Ran 13 tests in 13.700s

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
Ran 16 tests in 0.356s

OK

```

## test_security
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
Ran 25 tests in 5.756s

OK

```
