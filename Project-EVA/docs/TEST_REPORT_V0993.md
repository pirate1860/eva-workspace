# V0.9.9.3 最终实际测试
78项通过，5新增、73历史，357未重跑。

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
Ran 16 tests in 21.301s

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
Ran 15 tests in 18.486s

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
Ran 7 tests in 9.424s

OK

```

## test_periodic_review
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
test_approval_actor_isolation (test_periodic_review.Periodic.test_approval_actor_isolation) ... ok
test_approval_detail_stale (test_periodic_review.Periodic.test_approval_detail_stale) ... ok
test_approval_details_and_consumed (test_periodic_review.Periodic.test_approval_details_and_consumed) ... ok
test_bounds (test_periodic_review.Periodic.test_bounds) ... ok
test_cancel_stops_chain (test_periodic_review.Periodic.test_cancel_stops_chain) ... ok
test_idempotent_submission (test_periodic_review.Periodic.test_idempotent_submission) ... ok
test_integrity_receipt (test_periodic_review.Periodic.test_integrity_receipt) ... ok
test_preview_only_then_approve (test_periodic_review.Periodic.test_preview_only_then_approve) ... ok
test_reader_denied (test_periodic_review.Periodic.test_reader_denied) ... ok
test_reopen_preserves_pending (test_periodic_review.Periodic.test_reopen_preserves_pending) ... ok
test_restore_cancels_pending (test_periodic_review.Periodic.test_restore_cancels_pending) ... ok
test_revoked_grant_stops_chain (test_periodic_review.Periodic.test_revoked_grant_stops_chain) ... ok
test_rule_revision_change (test_periodic_review.Periodic.test_rule_revision_change) ... ok
test_stale_approval (test_periodic_review.Periodic.test_stale_approval) ... ok

----------------------------------------------------------------------
Ran 14 tests in 19.534s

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
Ran 11 tests in 15.205s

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
Ran 7 tests in 6.240s

OK

```

## Node
```text
TAP version 13
# Subtest: reject absolute and protocol-relative API URLs before fetch
ok 1 - reject absolute and protocol-relative API URLs before fetch
  ---
  duration_ms: 4.26933
  type: 'test'
  ...
# Subtest: session reset clears query and pending dialog state
ok 2 - session reset clears query and pending dialog state
  ---
  duration_ms: 0.901727
  type: 'test'
  ...
# Subtest: JSON response from expired session cannot update state
ok 3 - JSON response from expired session cannot update state
  ---
  duration_ms: 1.717687
  type: 'test'
  ...
# Subtest: failed library switch clears prior selection and visible document
ok 4 - failed library switch clears prior selection and visible document
  ---
  duration_ms: 1.428197
  type: 'test'
  ...
# Subtest: partial document detail failure does not commit incomplete state
ok 5 - partial document detail failure does not commit incomplete state
  ---
  duration_ms: 1.636607
  type: 'test'
  ...
# Subtest: PDF safe wrapper forwards event and prevents concurrent actions
ok 6 - PDF safe wrapper forwards event and prevents concurrent actions
  ---
  duration_ms: 1.839838
  type: 'test'
  ...
# Subtest: approval defaults to no mutation and revoke calls only revoke endpoint
ok 7 - approval defaults to no mutation and revoke calls only revoke endpoint
  ---
  duration_ms: 14.760124
  type: 'test'
  ...
# Subtest: event subscription cancellation uses subscription ID, not preview job ID
ok 8 - event subscription cancellation uses subscription ID, not preview job ID
  ---
  duration_ms: 2.304396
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
# duration_ms 98.694638

```
