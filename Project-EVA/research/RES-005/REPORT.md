# REA / Craft Anything 专项可行性报告
2026-12-15
## 公共资料核查
REA: https://github.com/morluto/rea/blob/main/README.md
安装： https://github.com/morluto/rea/blob/main/docs/getting-started/installation.md
支持CLI/MCP及多类分析后端，目标分析在工具运行主机进行；安装可能更改代理配置，需隔离审查。
Craft Anything: https://github.com/storytold/craft-anything
架构： https://github.com/storytold/craft-anything/blob/main/docs/extending.md
支持研究、构建、比较、迭代工作流。Clean room为工具访问策略而非OS沙箱。公开说明仍标注early alpha，Codex适配器未经真实安装验证。
## 实际探测
PATH未找到rea、craft-anything、craft-anything-cli、cargo、rustc、ghidra；Node、npm、git存在。npm view rea-agents version --offline 返回ENOTCACHED。当前执行环境无外网安装能力，未运行安装脚本、未配置MCP、未取得固定版本二进制或授权原版样本。
## 结果
两个工具的实际执行均BLOCKED；不是工具质量不合格。自有合成排序函数和HTML结构夹具3项测试通过，仅验证研究输入及独立对照的准备工作，不算第三方工具运行或浏览器测试。原版研究任务见 TASKS.md，证据格式见 evidence_schema.json。
下一步在获准且具备依赖的环境，先固定版本和校验来源，隔离配置，运行合成样本后再开展原版授权研究。无需将工具作为EVA运行依赖。

## 实际测试日志
```text
test_rank (test_fixture.Fixture.test_rank) ... ok
test_tie (test_fixture.Fixture.test_tie) ... ok
test_visible_structure (test_fixture.Fixture.test_visible_structure) ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.001s

OK

```
