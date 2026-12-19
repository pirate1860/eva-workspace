# V0.9.4 实际测试
最终源码36项通过（10新增、26历史）。层级标签首次测试夹具假定欢迎文档位置错误，修正为读取实际位置后通过。累计392测试资产，356历史未重跑。Node语法检查通过；无真实浏览器、原版或正式服务验收。

## test_cross_library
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
test_classify_additive_and_repeat (test_cross_library.CrossLibrary.test_classify_additive_and_repeat) ... ok
test_classify_reject_stale_and_scope (test_cross_library.CrossLibrary.test_classify_reject_stale_and_scope) ... ok
test_global_order_and_page (test_cross_library.CrossLibrary.test_global_order_and_page) ... ok
test_permission_isolation (test_cross_library.CrossLibrary.test_permission_isolation) ... ok
test_replicants_and_trash (test_cross_library.CrossLibrary.test_replicants_and_trash) ... ok
test_validation (test_cross_library.CrossLibrary.test_validation) ... ok

----------------------------------------------------------------------
Ran 6 tests in 9.863s

OK

```

## test_tag_tree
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
test_http_scope_and_trash (test_tag_tree.TagTree.test_http_scope_and_trash) ... ok
test_literal_legacy (test_tag_tree.TagTree.test_literal_legacy) ... ok
test_projection (test_tag_tree.TagTree.test_projection) ... ok
test_virtual_parent (test_tag_tree.TagTree.test_virtual_parent) ... ok

----------------------------------------------------------------------
Ran 4 tests in 2.740s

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
Ran 7 tests in 10.049s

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
Ran 5 tests in 7.414s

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
Ran 1 test in 2.727s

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
Ran 7 tests in 9.811s

OK

```

## Node
```text
TAP version 13
# Subtest: reject absolute and protocol-relative API URLs before fetch
ok 1 - reject absolute and protocol-relative API URLs before fetch
  ---
  duration_ms: 6.854623
  type: 'test'
  ...
# Subtest: session reset clears query and pending dialog state
ok 2 - session reset clears query and pending dialog state
  ---
  duration_ms: 1.564565
  type: 'test'
  ...
# Subtest: JSON response from expired session cannot update state
ok 3 - JSON response from expired session cannot update state
  ---
  duration_ms: 1.955564
  type: 'test'
  ...
# Subtest: failed library switch clears prior selection and visible document
ok 4 - failed library switch clears prior selection and visible document
  ---
  duration_ms: 3.577613
  type: 'test'
  ...
# Subtest: partial document detail failure does not commit incomplete state
ok 5 - partial document detail failure does not commit incomplete state
  ---
  duration_ms: 1.441463
  type: 'test'
  ...
# Subtest: PDF safe wrapper forwards event and prevents concurrent actions
ok 6 - PDF safe wrapper forwards event and prevents concurrent actions
  ---
  duration_ms: 1.292383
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
# duration_ms 112.183709

```
