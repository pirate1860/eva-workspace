# V0.9.8 实际专项测试
11项通过。以下是最终执行日志；环境中无关的电子表格预热警告不影响测试退出码。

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
test_bad_pdf (__main__.Parser.test_bad_pdf) ... ok
test_chinese (__main__.Parser.test_chinese) ... ok
test_html (__main__.Parser.test_html) ... ok
test_invalid_name (__main__.Parser.test_invalid_name) ... ok
test_large_input (__main__.Parser.test_large_input) ... ok
test_output_bound (__main__.Parser.test_output_bound) ... ok
test_timeout (__main__.Parser.test_timeout) ... ok
test_xml_entity_rejected (__main__.Parser.test_xml_entity_rejected) ... ok
test_devices (__main__.WindowsNames.test_devices) ... ok
test_invalid (__main__.WindowsNames.test_invalid) ... ok
test_unicode (__main__.WindowsNames.test_unicode) ... ok

----------------------------------------------------------------------
Ran 11 tests in 7.913s

OK

```

资源探针：
```json
{"RLIMIT_AS": [536870912, 536870912], "RLIMIT_CPU": [5, 6], "RLIMIT_CORE": [0, 0], "RLIMIT_FSIZE": [4194304, 4194304], "allocation_rejected": true, "file_limit_enforced": true}

```
