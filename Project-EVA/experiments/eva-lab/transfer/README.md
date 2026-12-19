# V0.0.6 传输实验
在本目录运行 `python -B -m unittest -v`；依赖沿用 persistence/requirements-lab.txt。
以 SQLite 文件数据库、真实本地文件系统、单 Transfer 实例的进程内锁运行。
上传会话 OPEN -> COMMITTED / ABORTED；分片可乱序、重传、重启续传，完成操作幂等。完成时以 1 MiB 块组装校验，文档及会话状态同一数据库事务提交。失败可能留下物理对象，重试可复用。对账只列出缺失、未注册、开放会话关联及人工复核候选，不删除任何文件。
HTTP 接口仅在 TestClient 内使用固定测试主体；不是认证系统，不得部署到网络。Range 支持单区间、后缀、开放尾端及 ETag If-Range；不支持多区间、日期 If-Range、真实 PDF 浏览器验收。Range 读取仅校验长度，未逐次校验整文件哈希。
限制：单实例锁不保护多进程或独立 repository 写入；对账不是一致快照。没有租约、过期清理、自动 GC、真实 S3 multipart、签名链接、限速、网络断线或真实 PG 并发验证。分片保留在暂存目录，提交与取消均不自动删除；长事务与同步 I/O 需重构。当前 24 MiB 合成文件实验不证明 GB/TB 规模性能。
