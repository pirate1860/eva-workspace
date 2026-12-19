# V0.9.9 正式验收操作手册

所有41项当前均NOT_RUN（正式环境证据）；本地测试证据不替代实机。仅使用独立合成数据及专用候选环境。记录候选摘要、时间、环境、操作者、步骤、观察、附件SHA-256；不记录密钥。使用现有 evidence template 和 review_release_evidence.py；结构通过不等于验收通过。

## postgres_live
- `PG-01-empty-migration`：在专用空库执行正式迁移并核对表和迁移版本。记录实际观察与可核验附件；未执行或不满足目标不得PASS。
- `PG-02-schema-constraints`：检查真实约束、跨库外键及违规写入拒绝。记录实际观察与可核验附件；未执行或不满足目标不得PASS。
- `PG-03-role-isolation`：使用独立角色验证越权读写拒绝。记录实际观察与可核验附件；未执行或不满足目标不得PASS。
- `PG-04-concurrent-writes`：双连接并发修改同一修订，检查冲突及原子性。记录实际观察与可核验附件；未执行或不满足目标不得PASS。

## s3_live
- `S3-01-conditional-write`：使用独立前缀写入相同摘要两次，观察条件请求。记录实际观察与可核验附件；未执行或不满足目标不得PASS。
- `S3-02-digest-readback`：读回对象逐字节核对摘要及长度。记录实际观察与可核验附件；未执行或不满足目标不得PASS。
- `S3-03-network-failure`：在测试代理或隔离网络中注入可控失败，检查不发布损坏引用。记录实际观察与可核验附件；未执行或不满足目标不得PASS。

## restore_fault
- `REC-01-backup`：停止写入并生成专用合成库及对象备份。记录实际观察与可核验附件；未执行或不满足目标不得PASS。
- `REC-02-restore`：恢复到独立目标并逐对象校验。记录实际观察与可核验附件；未执行或不满足目标不得PASS。
- `REC-03-corruption-rejection`：破坏备份副本，验证拒绝发布。记录实际观察与可核验附件；未执行或不满足目标不得PASS。
- `REC-04-session-revocation`：使用恢复前测试会话验证失效。记录实际观察与可核验附件；未执行或不满足目标不得PASS。

## react_build
- `UI-01-clean-install`：从批准依赖源生成审核锁，清洁安装。记录实际观察与可核验附件；未执行或不满足目标不得PASS。
- `UI-02-typecheck-build`：运行类型检查与正式构建，保留日志。记录实际观察与可核验附件；未执行或不满足目标不得PASS。
- `UI-03-system-api-compatibility`：通过统一84路径接口契约验证真实构建。记录实际观察与可核验附件；未执行或不满足目标不得PASS。

## browser_workflow
- `UI-04-login-navigation`：真实浏览器登录并切换库和分组。记录实际观察与可核验附件；未执行或不满足目标不得PASS。
- `UI-05-edit-conflict`：双会话同时编辑同修订并观察冲突。记录实际观察与可核验附件；未执行或不满足目标不得PASS。
- `UI-06-transfer`：上传下载并核对摘要。记录实际观察与可核验附件；未执行或不满足目标不得PASS。
- `UI-07-pdf-annotation`：阅读合成PDF并保存批注后重开。记录实际观察与可核验附件；未执行或不满足目标不得PASS。
- `UI-08-saved-query`：创建字段查询并重开验证结果。记录实际观察与可核验附件；未执行或不满足目标不得PASS。

## windows_x86_64
- `WIN-01-install-start`：记录OS及架构，独立环境安装启动。记录实际观察与可核验附件；未执行或不满足目标不得PASS。
- `WIN-02-paths-unicode`：导入中文、Unicode和边界名称合成文件。记录实际观察与可核验附件；未执行或不满足目标不得PASS。
- `WIN-03-backup-restart`：停止服务，备份恢复并重启验证。记录实际观察与可核验附件；未执行或不满足目标不得PASS。

## kylin_arm64
- `KYL-01-browser-architecture`：记录设备架构、OS和浏览器版本。记录实际观察与可核验附件；未执行或不满足目标不得PASS。
- `KYL-02-core-workflow`：执行登录、查找、编辑及权限流程。记录实际观察与可核验附件；未执行或不满足目标不得PASS。
- `KYL-03-file-exchange`：上传下载中文名称文件并校验摘要。记录实际观察与可核验附件；未执行或不满足目标不得PASS。

## large_transfer
- `PERF-01-distinct-content`：真实网络上传不同摘要文件并导出校验。记录实际观察与可核验附件；未执行或不满足目标不得PASS。
- `PERF-02-overlimit`：单文件及批次边界超限，验证无状态污染。记录实际观察与可核验附件；未执行或不满足目标不得PASS。
- `PERF-03-network-resume`：可控断网或进程重启后续传并校验。记录实际观察与可核验附件；未执行或不满足目标不得PASS。
- `PERF-04-1GiB`：实现并验证1GiB级目标；当前上限不支持，保持阻断。记录实际观察与可核验附件；未执行或不满足目标不得PASS。

## parser_isolation
- `SAFE-01-resource-limit`：使用真正OS隔离配置验证CPU、内存、磁盘及进程树限制。记录实际观察与可核验附件；未执行或不满足目标不得PASS。
- `SAFE-02-malformed-document`：合成异常文档导致解析失败但服务存活。记录实际观察与可核验附件；未执行或不满足目标不得PASS。
- `SAFE-03-no-network`：在隔离测试端点验证网络访问被拒绝并记录系统策略。记录实际观察与可核验附件；未执行或不满足目标不得PASS。

## original_parity
- `REF-01-version-frozen`：记录合法安装的原版具体版本/build/edition及OS。记录实际观察与可核验附件；未执行或不满足目标不得PASS。
- `REF-02-object-identity`：同一合成对象执行引用、编辑、复制、删除并对比。记录实际观察与可核验附件；未执行或不满足目标不得PASS。
- `REF-03-search`：同一语料执行固定查询，记录结果及范围。记录实际观察与可核验附件；未执行或不满足目标不得PASS。
- `REF-04-rules`：执行手动、定时、事件规则并记录修改与触发。记录实际观察与可核验附件；未执行或不满足目标不得PASS。
- `REF-05-reader`：对照PDF批注、Markdown和阅读流程。记录实际观察与可核验附件；未执行或不满足目标不得PASS。
- `REF-06-intelligence`：同一合成语料记录See Also/Classify候选排名及归档行为。记录实际观察与可核验附件；未执行或不满足目标不得PASS。

## scope_review
- `SCOPE-01-p0`：审核21项P0及每项剩余缺口。记录实际观察与可核验附件；未执行或不满足目标不得PASS。
- `SCOPE-02-p1`：审核4项P1及可接受限制。记录实际观察与可核验附件；未执行或不满足目标不得PASS。
- `SCOPE-03-deferred`：明确批准3项P2暂缓及其他排除范围。记录实际观察与可核验附件；未执行或不满足目标不得PASS。
