# V0.2.7 实际测试报告
本轮新增16项通过：13项 Node state/API 模拟 transport，3项 FastAPI TestClient/静态资源夹具。TypeScript state 严格编译、TSX语法解析通过。完整 npm run build 实际失败（React相关依赖缺失），未运行 Vite 或真实浏览器。历史253项未重跑，累计269项测试资产。旧应用与候选基础设施源文件保持不变。环境 spreadsheet warmup 警告与 EVA 无关。
## Node
```text
TAP version 13
# Subtest: login and authenticated navigation
ok 1 - login and authenticated navigation
  ---
  duration_ms: 21.422962
  type: 'test'
  ...
# Subtest: search count and smart group
ok 2 - search count and smart group
  ---
  duration_ms: 3.133179
  type: 'test'
  ...
# Subtest: refresh retains selection
ok 3 - refresh retains selection
  ---
  duration_ms: 1.621516
  type: 'test'
  ...
# Subtest: empty view clears private content
ok 4 - empty view clears private content
  ---
  duration_ms: 1.229376
  type: 'test'
  ...
# Subtest: save binds revision
ok 5 - save binds revision
  ---
  duration_ms: 3.149393
  type: 'test'
  ...
# Subtest: stale draft not submitted
ok 6 - stale draft not submitted
  ---
  duration_ms: 0.790338
  type: 'test'
  ...
# Subtest: late view response ignored
ok 7 - late view response ignored
  ---
  duration_ms: 1.171761
  type: 'test'
  ...
# Subtest: logout discards late private response
ok 8 - logout discards late private response
  ---
  duration_ms: 1.913097
  type: 'test'
  ...
# Subtest: 401 clears session
ok 9 - 401 clears session
  ---
  duration_ms: 1.35327
  type: 'test'
  ...
# Subtest: 403/404 error does not retain prior document
ok 10 - 403/404 error does not retain prior document
  ---
  duration_ms: 1.630439
  type: 'test'
  ...
# Subtest: API rejects external URL and redirects
ok 11 - API rejects external URL and redirects
  ---
  duration_ms: 1.706221
  type: 'test'
  ...
# Subtest: navigation cannot replace in-flight save
ok 12 - navigation cannot replace in-flight save
  ---
  duration_ms: 2.587984
  type: 'test'
  ...
# Subtest: server revision conflict is surfaced
ok 13 - server revision conflict is surfaced
  ---
  duration_ms: 1.006657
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
# duration_ms 111.435354

```
## Python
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
test_workspace_contract (test_contract.Contract.test_workspace_contract) ... ok
test_missing_build (test_host.Host.test_missing_build) ... ok
test_same_origin_fixture (test_host.Host.test_same_origin_fixture) ... ok

----------------------------------------------------------------------
Ran 3 tests in 1.997s

OK

```
## Build blocker (first diagnostics)
```text

> eva-workspace-candidate@0.2.7 build
> tsc --noEmit -p tsconfig.json && vite build

src/main.tsx(1,61): error TS2307: Cannot find module 'react' or its corresponding type declarations.
src/main.tsx(2,26): error TS2307: Cannot find module 'react-dom/client' or its corresponding type declarations.
src/main.tsx(13,24): error TS7026: JSX element implicitly has type 'any' because no interface 'JSX.IntrinsicElements' exists.
src/main.tsx(13,24): error TS2875: This JSX tag requires the module path 'react/jsx-runtime' to exist, but none could be found. Make sure you have types for the appropriate package installed.
src/main.tsx(13,48): error TS7026: JSX element implicitly has type 'any' because no interface 'JSX.IntrinsicElements' exists.
src/main.tsx(13,76): error TS7026: JSX element implicitly has type 'any' because no interface 'JSX.IntrinsicElements' exists.
src/main.tsx(13,84): error TS7026: JSX element implicitly has type 'any' because no interface 'JSX.IntrinsicElements' exists.
src/main.tsx(13,95): error TS7026: JSX element implicitly has type 'any' because no interface 'JSX.IntrinsicElements' exists.
src/main.tsx(13,100): error TS7026: JSX element implicitly has type 'any' because no interface 'JSX.IntrinsicElements' exists.
src/main.tsx(13,120): error TS7026: JSX element implicitly has type 'any' because no interface 'JSX.IntrinsicElements' exists.
src/main.tsx(13,124): error TS7026: JSX element implicitly has type 'any' because no interface 'JSX.IntrinsicElements' exists.
src/main.tsx(13,140): error TS7006: Parameter 'e' implicitly has an 'any' type.
src/main.tsx(13,217): error TS7026: JSX element implicitly has type 'any' because no interface 'JSX.IntrinsicElements' exists.
src/main.tsx(13,227): error TS7026: JSX element implicitly has type 'any' because no interface 'JSX.IntrinsicElements' exists.
src/main.tsx(13,294): error TS7006: Parameter 'e' implicitly has an 'any' type.
src/main.tsx(13,327): error TS7026: JSX element implicitly has type 'any' because no interface 'JSX.IntrinsicElements' exists.
src/main.tsx(13,335): error TS7026: JSX element implicitly has type 'any' because no interface 'JSX.IntrinsicElements' exists.
src/main.tsx(13,344): error TS7026: JSX element implicitly has type 'any' because no interface 'JSX.IntrinsicElements' exists.
src/main.tsx(13,435): error TS7006: Parameter 'e' implicitly has an 'any' type.
src/main.tsx(13,468): error TS7026: JSX element implicitly has type 'any' because no interface 'JSX.IntrinsicElements' exists.
src/main.tsx(13,476): error TS7026: JSX element implicitly has type 'any' because no interface 'JSX.IntrinsicElements' exists.
src/main.tsx(13,524): error TS7026: JSX element implicitly has type 'any' because no interface 'JSX.IntrinsicElements' exists.
src/main.tsx(13,533): error TS7026: JSX element implicitly has type 'any' because no interface 'JSX.IntrinsicElements' exists.
src/main.tsx(13,540): error TS7026: JSX element implicitly has type 'any' because no interface 'JSX.IntrinsicElements' exists.
src/main.tsx(13,565): error TS7026: JSX element implicitly has type 'any' because no interface 'JSX.IntrinsicElements' exists.
src/main.tsx(13,569): error TS7026: JSX element implicitly has type 'any' because no interface 'JSX.IntrinsicElements' exists.
src/main.tsx(14,79): error TS7006: Parameter 'x' implicitly has an 'any' type.
src/main.tsx(14,185): error TS7006: Parameter 'x' implicitly has an 'any' type.
src/main.tsx(15,138): error TS7006: Parameter 'x' implicitly has an 'any' type.
src/main.tsx(15,273): error TS7006: Parameter 'g' implicitly has an 'any' type.
src/main.tsx(16,11): error TS7026: JSX element implicitly has type 'any' because no interface 'JSX.IntrinsicElements' exists.
src/main.tsx(16,19): error TS7026: JSX element implicitly has type 'any' because no interface 'JSX.IntrinsicElements' exists.
src/main.tsx(16,48): error TS7026: JSX element implicitly has type 'any' because no interface 'JSX.IntrinsicElements' exists.
src/main.tsx(16,57): error TS7026: JSX element implicitly has type 'any' because no interface 'JSX.IntrinsicElements' exists.
src/main.tsx(16,92): error TS7006: Parameter 'e' implicitly has an 'any' type.
src/main.tsx(16,178): error TS7026: JSX element implicitly has type 'any' because no interface 'JSX.IntrinsicElements' exists.
src/main.tsx(16,254): error TS7006: Parameter 'e' implicitly has an 'any' type.
src/main.tsx(16,284): error TS7026: JSX element implicitly has type 'any' because no interface 'JSX.IntrinsicElements' exists.
src/main.tsx(16,331): error TS7026: JSX element implicitly has type 'any' because no interface 'JSX.IntrinsicElements' exists.
src/main.tsx(16,340): error TS7026: JSX element implicitly has type 'any' because no interface 'JSX.IntrinsicElements' exists.
src/main.tsx(16,347): error TS7026: JSX element implicitly has type 'any' because no interface 'JSX.IntrinsicElements' exists.
src/main.tsx(16,365): error TS7026: JSX element implicitly has type 'any' because no interface 'JSX.IntrinsicElements
```
