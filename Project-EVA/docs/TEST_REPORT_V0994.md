# V0.9.9.4 最终实际测试
55项通过，3新增、52历史，383未重跑。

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
test_body_dependency_revalidation (test_event_review.EventReview.test_body_dependency_revalidation) ... ok
test_body_dependency_success (test_event_review.EventReview.test_body_dependency_success) ... ok
test_body_dependency_unavailable (test_event_review.EventReview.test_body_dependency_unavailable) ... ok
test_cancel_consumed (test_event_review.EventReview.test_cancel_consumed) ... ok
test_cancel_other_actor (test_event_review.EventReview.test_cancel_other_actor) ... ok
test_cancel_waiting (test_event_review.EventReview.test_cancel_waiting) ... ok
test_create_preview_and_approve (test_event_review.EventReview.test_create_preview_and_approve) ... ok
test_dedup (test_event_review.EventReview.test_dedup) ... ok
test_edit_and_single_use (test_event_review.EventReview.test_edit_and_single_use) ... ok
test_integrity_event_receipt (test_event_review.EventReview.test_integrity_event_receipt) ... ok
test_legacy_event_approval_blocked (test_event_review.EventReview.test_legacy_event_approval_blocked) ... ok
test_no_match (test_event_review.EventReview.test_no_match) ... ok
test_only_trigger_document (test_event_review.EventReview.test_only_trigger_document) ... ok
test_other_actor (test_event_review.EventReview.test_other_actor) ... ok
test_restore_waiting_subscription (test_event_review.EventReview.test_restore_waiting_subscription) ... ok
test_scope_scheduled (test_event_review.EventReview.test_scope_scheduled) ... ok
test_scope_stale_revision (test_event_review.EventReview.test_scope_stale_revision) ... ok
test_scope_tamper (test_event_review.EventReview.test_scope_tamper) ... ok
test_stale_rule (test_event_review.EventReview.test_stale_rule) ... ok

----------------------------------------------------------------------
Ran 19 tests in 26.568s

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
Ran 10 tests in 14.400s

OK

```

## test_approval_lifecycle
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
test_actor_isolation (test_approval_lifecycle.Lifecycle.test_actor_isolation) ... ok
test_consumed_replay (test_approval_lifecycle.Lifecycle.test_consumed_replay) ... ok
test_expiry_boundary (test_approval_lifecycle.Lifecycle.test_expiry_boundary) ... ok
test_history_excludes_pending_and_revoked (test_approval_lifecycle.Lifecycle.test_history_excludes_pending_and_revoked) ... ok
test_legacy_rejected (test_approval_lifecycle.Lifecycle.test_legacy_rejected) ... ok
test_periodic_expiry (test_approval_lifecycle.Lifecycle.test_periodic_expiry) ... ok
test_restore_revokes_pending (test_approval_lifecycle.Lifecycle.test_restore_revokes_pending) ... ok
test_revoke_idempotent (test_approval_lifecycle.Lifecycle.test_revoke_idempotent) ... ok
test_schedule_expiry (test_approval_lifecycle.Lifecycle.test_schedule_expiry) ... ok
test_worker_expired (test_approval_lifecycle.Lifecycle.test_worker_expired) ... ok
test_worker_revoked (test_approval_lifecycle.Lifecycle.test_worker_revoked) ... ok

----------------------------------------------------------------------
Ran 11 tests in 15.429s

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
Ran 7 tests in 8.874s

OK

```

## Node
```text
TAP version 13
# Subtest: reject absolute and protocol-relative API URLs before fetch
ok 1 - reject absolute and protocol-relative API URLs before fetch
  ---
  duration_ms: 4.593206
  type: 'test'
  ...
# Subtest: session reset clears query and pending dialog state
ok 2 - session reset clears query and pending dialog state
  ---
  duration_ms: 1.000313
  type: 'test'
  ...
# Subtest: JSON response from expired session cannot update state
ok 3 - JSON response from expired session cannot update state
  ---
  duration_ms: 1.151677
  type: 'test'
  ...
# Subtest: failed library switch clears prior selection and visible document
ok 4 - failed library switch clears prior selection and visible document
  ---
  duration_ms: 2.507134
  type: 'test'
  ...
# Subtest: partial document detail failure does not commit incomplete state
ok 5 - partial document detail failure does not commit incomplete state
  ---
  duration_ms: 0.859253
  type: 'test'
  ...
# Subtest: PDF safe wrapper forwards event and prevents concurrent actions
ok 6 - PDF safe wrapper forwards event and prevents concurrent actions
  ---
  duration_ms: 0.818252
  type: 'test'
  ...
# Subtest: approval defaults to no mutation and revoke calls only revoke endpoint
ok 7 - approval defaults to no mutation and revoke calls only revoke endpoint
  ---
  duration_ms: 14.054796
  type: 'test'
  ...
# Subtest: event subscription cancellation uses subscription ID, not preview job ID
ok 8 - event subscription cancellation uses subscription ID, not preview job ID
  ---
  duration_ms: 1.439062
  type: 'test'
  ...
1..8
# tests 8
# suites 0
# pass 8
# fail 0
# cancelled 0
# skipped 0
# todo 0
# duration_ms 107.042104

```
