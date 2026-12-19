# 持久化实验
在本目录使用兼容 Python 环境安装 requirements-lab.txt 后运行 `python -B -m unittest -v`。仅在合成数据及临时目录执行。
目标 PG DDL 位于 migrations/0001_initial.sql，仅编译生成，未在 PG 执行。SQLAlchemy Core 模型为当前候选；没有 Alembic 正式迁移体系。
API 通过 TestClient 执行，暂不提供公共服务入口。仅支持 UTF-8 文本接口；内部 repository 支持 bytes。真实大文件流式、multipart、Range、权限、审计、后台队列、GC 及协调备份尚未实现。
本地存储写入先于数据库事务；失败时宁可留下未引用文件，不自动删除可能仍被其他请求引用的内容。未来需实现上传租约、引用安全回收、对账及故障恢复。当前全局哈希去重仅为实验，正式权限域待设计。
