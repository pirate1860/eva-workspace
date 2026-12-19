# V0.8.1 数据一致性与故障恢复
system_integrity.check 使用 SQLite mode=ro 连接，不再构建运行应用；保留基础对象摘要、外键、分组环、文档状态与索引检查。新增任务JSON结构、终态结果、批量提交收据对应上传会话及初始版本、批准式规则收据检查。不是完整数据库约束证明：未覆盖全部任务类型语义、所有收据字段或恶意伪造。
system_backup.save 在复制前执行系统级诊断，recover 在发布目标目录前执行诊断；异常拒绝正常备份/恢复。已损坏系统如需抢救，应先保留独立取证副本，勿运行自动修复。孤立对象只警告，不删除。诊断及备份必须停止所有写入者，未提供OS排他锁、在线一致性或断电持久性保证。只读连接不等于操作系统层绝对无副作用。真实PG/S3及正式恢复未运行。
运行：在 infrastructure/production_candidate/system 下执行 python system_integrity.py <data> --offline；python system_backup.py backup <source> <destination> --offline。恢复使用 restore 子命令。目标必须不存在。
