# V0.9.9.5 最终实际测试
66项通过，3新增、63历史，375未重跑。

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
test_terminal_extraction_failure (test_event_review.EventReview.test_terminal_extraction_failure) ... ok
test_wait_for_extraction_retry (test_event_review.EventReview.test_wait_for_extraction_retry) ... ok
test_wait_for_ocr_retry (test_event_review.EventReview.test_wait_for_ocr_retry) ... ok

----------------------------------------------------------------------
Ran 22 tests in 28.363s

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
Ran 10 tests in 13.794s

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
Ran 16 tests in 0.411s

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
Ran 11 tests in 14.863s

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
Ran 7 tests in 5.941s

OK

```
