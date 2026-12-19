# V0.9.0 正式验收证据体系
基线V0.8.5，372项历史业务回归通过，未重跑。新增11门槛及细分测试用例、证据格式与审核工具。每个用例记录case_id、gate、result、operator、environment、procedure、observed、带时区executed_at、artifacts列表（相对路径及SHA-256），顶层记录format=1及candidate_manifest_sha256（候选FILE_MANIFEST.json文件的摘要）。用例清单为候选验收计划，尚未实际执行。
使用独立目录存放EVIDENCE.json及日志等证据文件；执行 `python scripts/review_release_evidence.py <evidence_dir> --candidate <工程根目录>`。退出0仅代表结构与所列附件摘要检查通过，缺失用例仍OPEN；全部自报PASS也仅REVIEW_REQUIRED，release始终BLOCKED。退出2代表无效证据。工具不验证签名、身份、日志真实性、候选文件与清单一致性（另运行release_preflight.py）、测试过程或附件内容是否证明结果。不得将测试夹具作为正式证据。不得记录密码、Token、真实客户资料。
证据采集须使用专用合成库、独立候选环境，不自动连接服务。以下是每门槛的最低验收任务，详细ID见specifications/RELEASE_CASES_V090.json。

- **postgres_live**：独立候选库；记录PG版本及角色，实际迁移、约束检查、授权拒绝与并发冲突；不得接触生产库
- **s3_live**：独立桶前缀；条件写入、读回摘要及可控网络故障；保留对象请求结果，脱敏凭据
- **restore_fault**：独立合成库；备份、恢复、损坏拒绝、旧会话失效；记录源目标摘要
- **react_build**：锁定依赖，干净安装、类型检查和构建；验证统一系统API，不用旧Core接口替代
- **browser_workflow**：真实浏览器；登录、导航、编辑冲突、上传下载、PDF批注、保存查询
- **windows_x86_64**：实际Windows x86-64服务端；安装启动、中文路径、备份与重启
- **kylin_arm64**：实际麒麟ARM64浏览器；记录OS及架构、浏览器版本、核心操作及文件交换
- **large_transfer**：不同内容批次、超限拒绝、真实网络中断续传及1GiB目标；逐项记录字节、摘要和资源消耗；目标尚未支持
- **parser_isolation**：隔离合成恶意/异常文档样本；验证资源限制、错误隔离和无网络访问；不使用真实用户资料
- **original_parity**：冻结原版具体版本与环境，使用合成语料，记录身份、搜索、规则、阅读、智能推荐行为；不复制专有代码
- **scope_review**：逐项审核21 P0、4 P1、3 P2，记录未完成能力及明确批准的发行范围

下一轮V0.9.1优先检查真实PG/S3候选环境；缺失环境时继续安全、可复现的离线工程验证，不伪造证据。
