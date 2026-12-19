# V0.8.0 实际测试
5项预检测试及1项隔离冒烟通过。352项历史业务测试本轮未重跑；统一回归入口未完整执行。正式环境未验收。环境spreadsheet warmup警告与EVA无关。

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
test_hash_and_tamper (test_release_preflight.Preflight.test_hash_and_tamper) ... ok
test_missing_manifest (test_release_preflight.Preflight.test_missing_manifest) ... ok
test_release_fail_closed (test_release_preflight.Preflight.test_release_fail_closed) ... ok
test_secrets_not_disclosed (test_release_preflight.Preflight.test_secrets_not_disclosed) ... ok
test_traversal (test_release_preflight.Preflight.test_traversal) ... ok

----------------------------------------------------------------------
Ran 5 tests in 0.011s

OK

{"status": "PASS", "scope": "isolated local ASGI smoke; not live network or browser"}

```
