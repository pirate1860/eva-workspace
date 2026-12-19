# EVA 离线维护指南
先停止全部 EVA 进程。以下命令从工程根目录运行，使用已配置的 Python 环境。路径示例为非敏感实验数据。
```
python apps/eva-server/integration/maintenance.py check local-data --offline
python apps/eva-server/integration/maintenance.py backup local-data backups/snapshot-001 --offline
python apps/eva-server/integration/maintenance.py verify backups/snapshot-001 --offline
python apps/eva-server/integration/maintenance.py restore backups/snapshot-001 restored-data --offline
python apps/eva-server/integration/server.py serve --data restored-data
```
恢复目标必须不存在；不会覆盖源。重新登录，旧令牌全部失效。备份不加密，须妥善保护。备份与恢复仅支持当前本地 SQLite/CAS 实验。禁止并发写入。
已有0.0.9数据：先离线备份并验证，然后运行 `python apps/eva-server/integration/server.py adopt --data local-data`，按提示确认。仅检查已知表、列、主键及完整性并升级为 schema 2，不是通用升级。未知结构拒绝处理。首次使用仍按原 README 的 setup/init/start 操作。
