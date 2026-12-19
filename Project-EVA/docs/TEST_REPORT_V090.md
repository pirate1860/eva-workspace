# V0.9.0 实际测试
8项新增证据审核工具测试通过，均为合成夹具。372项历史业务测试未重跑。11项正式门槛没有新增实地验收证据。Spreadsheet warmup警告与EVA无关。
```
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
test_candidate_mismatch (test_review_release_evidence.Review.test_candidate_mismatch) ... ok
test_complete_still_blocked (test_review_release_evidence.Review.test_complete_still_blocked) ... ok
test_duplicate (test_review_release_evidence.Review.test_duplicate) ... ok
test_failed_case (test_review_release_evidence.Review.test_failed_case) ... ok
test_missing (test_review_release_evidence.Review.test_missing) ... ok
test_missing_timestamp_offset (test_review_release_evidence.Review.test_missing_timestamp_offset) ... ok
test_tamper (test_review_release_evidence.Review.test_tamper) ... ok
test_traversal (test_review_release_evidence.Review.test_traversal) ... ok

----------------------------------------------------------------------
Ran 8 tests in 0.005s

OK

```
