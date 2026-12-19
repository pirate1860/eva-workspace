# V0.6.2 实际测试报告
本轮58项通过（7新增、51历史回归），累计331业务测试资产，273项历史业务测试未重跑。新增覆盖Markdown结构/原始脚本保留为文本、权限、版本、DOCX/XLSX合成样本、块上限、PDF批注版本与删除。Node语法检查通过。真实浏览器、中文OCR质量、正式PG/S3、React、目标平台及原版未验收。环境 spreadsheet warmup 警告与EVA无关。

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
Ran 7 tests in 8.017s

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
Ran 10 tests in 12.701s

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
Ran 13 tests in 2.125s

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
Ran 14 tests in 22.226s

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
Ran 1 test in 1.971s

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
Ran 5 tests in 7.274s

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
Ran 8 tests in 9.369s

OK

```
