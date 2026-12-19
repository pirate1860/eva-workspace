# V0.9.9.8 最终实际测试
57项通过，6新增、51历史，396未重跑。日志含环境初始化警告和SQLite资源警告，测试退出码均0。

## test_parser_integration_v0998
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
test_automatic_process (test_parser_integration_v0998.ParserIntegration.test_automatic_process) ... ok
test_configuration (test_parser_integration_v0998.ParserIntegration.test_configuration) ... ok
test_explicit_process (test_parser_integration_v0998.ParserIntegration.test_explicit_process) ... /opt/pyvenv/lib/python3.13/site-packages/sqlalchemy/sql/compiler.py:4026: ResourceWarning: unclosed database in <sqlite3.Connection object at 0x7f949a646a10>
  ret = self.compilation_bindtemplate % {"name": name}
ResourceWarning: Enable tracemalloc to get the object allocation traceback
ok
test_failed_parser_blocks_event_approval (test_parser_integration_v0998.ParserIntegration.test_failed_parser_blocks_event_approval) ... ok
test_malformed_pdf (test_parser_integration_v0998.ParserIntegration.test_malformed_pdf) ... ok
test_timeout_no_inline_fallback (test_parser_integration_v0998.ParserIntegration.test_timeout_no_inline_fallback) ... ok

----------------------------------------------------------------------
Ran 6 tests in 14.147s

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
Ran 13 tests in 3.327s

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
Ran 10 tests in 17.520s

OK

```

## test_event_review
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
test_actual_chinese_ocr_event (test_event_review.EventReview.test_actual_chinese_ocr_event) ... ok
test_actual_ocr_event_preview (test_event_review.EventReview.test_actual_ocr_event_preview) ... ok
test_body_dependency_revalidation (test_event_review.EventReview.test_body_dependency_revalidation) ... ok
test_body_dependency_success (test_event_review.EventReview.test_body_dependency_success) ... ok
test_body_dependency_unavailable (test_event_review.EventReview.test_body_dependency_unavailable) ... ok
test_cancel_consumed (test_event_review.EventReview.test_cancel_consumed) ... ok
test_cancel_other_actor (test_event_review.EventReview.test_cancel_other_actor) ... ok
test_cancel_waiting (test_event_review.EventReview.test_cancel_waiting) ... ok
test_create_preview_and_approve (test_event_review.EventReview.test_create_preview_and_approve) ... ok
test_dedup (test_event_review.EventReview.test_dedup) ... ok
test_duplicate_provenance_rejected (test_event_review.EventReview.test_duplicate_provenance_rejected) ... ok
test_edit_and_single_use (test_event_review.EventReview.test_edit_and_single_use) ... ok
test_integrity_event_receipt (test_event_review.EventReview.test_integrity_event_receipt) ... ok
test_integrity_scope_mismatch (test_event_review.EventReview.test_integrity_scope_mismatch) ... ok
test_integrity_wrong_extraction_source (test_event_review.EventReview.test_integrity_wrong_extraction_source) ... ok
test_invalid_auto_ocr_language (test_event_review.EventReview.test_invalid_auto_ocr_language) ... ok
test_legacy_event_approval_blocked (test_event_review.EventReview.test_legacy_event_approval_blocked) ... /usr/lib/python3.13/typing.py:2104: ResourceWarning: unclosed database in <sqlite3.Connection object at 0x7f279a479010>
  def __instancecheck__(cls, instance):
ResourceWarning: Enable tracemalloc to get the object allocation traceback
ok
test_no_match (test_event_review.EventReview.test_no_match) ... ok
test_only_trigger_document (test_event_review.EventReview.test_only_trigger_document) ... ok
test_other_actor (test_event_review.EventReview.test_other_actor) ... ok
test_restore_waiting_subscription (test_event_review.EventReview.test_restore_waiting_subscription) ... ok
test_scope_scheduled (test_event_review.EventReview.test_scope_scheduled) ... ok
test_scope_stale_revision (test_event_review.EventReview.test_scope_stale_revision) ... ok
test_scope_tamper (test_event_review.EventReview.test_scope_tamper) ... ok
test_stale_rule (test_event_review.EventReview.test_stale_rule) ... ok
test_terminal_extraction_failure (test_event_review.EventReview.test_terminal_extraction_failure) ... ok
test_wait_for_extraction_retry (test_event_review.EventReview.test_wait_for_extraction_retry) ... ok
test_wait_for_ocr_retry (test_event_review.EventReview.test_wait_for_ocr_retry) ... ok

----------------------------------------------------------------------
Ran 28 tests in 39.164s

OK

```
