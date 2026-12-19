# V0.9.2 实际测试
33项通过，2新增、31历史。其余349项未重跑。React完整构建、真实浏览器及目标平台未验收。

## test_react_host_v092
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
test_missing_build (test_react_host_v092.UnifiedHost.test_missing_build) ... ok
test_unified_fixture (test_react_host_v092.UnifiedHost.test_unified_fixture) ... ok

----------------------------------------------------------------------
Ran 2 tests in 1.638s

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
Ran 5 tests in 8.668s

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
Ran 7 tests in 11.703s

OK

```

## React state
```text
TAP version 13
# Subtest: login and authenticated navigation
ok 1 - login and authenticated navigation
  ---
  duration_ms: 23.416625
  type: 'test'
  ...
# Subtest: search count and smart group
ok 2 - search count and smart group
  ---
  duration_ms: 3.475778
  type: 'test'
  ...
# Subtest: refresh retains selection
ok 3 - refresh retains selection
  ---
  duration_ms: 2.021581
  type: 'test'
  ...
# Subtest: empty view clears private content
ok 4 - empty view clears private content
  ---
  duration_ms: 2.030423
  type: 'test'
  ...
# Subtest: save binds revision
ok 5 - save binds revision
  ---
  duration_ms: 3.79495
  type: 'test'
  ...
# Subtest: stale draft not submitted
ok 6 - stale draft not submitted
  ---
  duration_ms: 0.832367
  type: 'test'
  ...
# Subtest: late view response ignored
ok 7 - late view response ignored
  ---
  duration_ms: 1.449481
  type: 'test'
  ...
# Subtest: logout discards late private response
ok 8 - logout discards late private response
  ---
  duration_ms: 1.835477
  type: 'test'
  ...
# Subtest: 401 clears session
ok 9 - 401 clears session
  ---
  duration_ms: 1.621464
  type: 'test'
  ...
# Subtest: 403/404 error does not retain prior document
ok 10 - 403/404 error does not retain prior document
  ---
  duration_ms: 1.638639
  type: 'test'
  ...
# Subtest: API rejects external URL and redirects
ok 11 - API rejects external URL and redirects
  ---
  duration_ms: 1.693556
  type: 'test'
  ...
# Subtest: navigation cannot replace in-flight save
ok 12 - navigation cannot replace in-flight save
  ---
  duration_ms: 2.719468
  type: 'test'
  ...
# Subtest: server revision conflict is surfaced
ok 13 - server revision conflict is surfaced
  ---
  duration_ms: 1.335169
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
# duration_ms 133.091214

```
## Workspace events
```text
TAP version 13
# Subtest: reject absolute and protocol-relative API URLs before fetch
ok 1 - reject absolute and protocol-relative API URLs before fetch
  ---
  duration_ms: 3.784796
  type: 'test'
  ...
# Subtest: session reset clears query and pending dialog state
ok 2 - session reset clears query and pending dialog state
  ---
  duration_ms: 1.066489
  type: 'test'
  ...
# Subtest: JSON response from expired session cannot update state
ok 3 - JSON response from expired session cannot update state
  ---
  duration_ms: 0.962291
  type: 'test'
  ...
# Subtest: failed library switch clears prior selection and visible document
ok 4 - failed library switch clears prior selection and visible document
  ---
  duration_ms: 2.45933
  type: 'test'
  ...
# Subtest: partial document detail failure does not commit incomplete state
ok 5 - partial document detail failure does not commit incomplete state
  ---
  duration_ms: 0.912371
  type: 'test'
  ...
# Subtest: PDF safe wrapper forwards event and prevents concurrent actions
ok 6 - PDF safe wrapper forwards event and prevents concurrent actions
  ---
  duration_ms: 0.77753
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
# duration_ms 77.152882

```
