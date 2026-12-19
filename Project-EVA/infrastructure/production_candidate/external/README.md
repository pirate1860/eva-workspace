# V0.2.5 External Indexing
独立内部候选。Registry(db,sec,allowed_roots) 由可信操作员配置绝对目录白名单；register(user,lib,path) 注册，scan(user,root_id) 显式扫描，inventory/search 查询缓存。无HTTP路径输入，无文件写入、移动或删除；不复制原件到CAS。正文缓存仍是敏感数据。
POSIX 使用目录描述符及 O_NOFOLLOW 逐层打开，拒绝路径穿越、符号链接及多硬链接文件，跳过不同设备。Windows 不支持时直接拒绝；尚未实现 Windows reparse point 检查。不能视为完整沙箱，根目录重命名、同设备 bind mount、目录并发变化等仍有风险。仅可信本地目录；不要将数据库目录加入白名单。
按路径保持记录身份，内容摘要变化增加修订号。唯一旧路径消失且设备/inode/摘要一致时推断移动；不保证跨设备、同时修改或 inode 重用识别。状态 AVAILABLE/MISSING/OFFLINE/BLOCKED；新阻塞文件不建立记录。扫描失败或预算超限不保证更新状态。查询返回最后一次成功扫描的缓存，不是实时文件可用性验证。
上限：500文件、2000目录项、16层、单文件16MiB、扫描64MiB。正文提取复用Core可信样本解析器。查询仅为独立子串匹配，未接入统一查询、持久倒排、任务队列、Core文档对象或HTTP。没有常驻Agent、文件监听、远程通信、备份恢复或真实PG验证。跨进程竞争未验收。
运行 python -m unittest -v test_external。Alembic 0005_external 离线生成。
