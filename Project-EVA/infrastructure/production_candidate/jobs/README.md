# V0.2.2 持久任务引擎候选
独立于 V0.2.0 Core 运行时；不自动启动后台服务。
状态：PENDING、RUNNING、RETRY_WAIT、SUCCEEDED、FAILED、CANCELLED。
任务定义按 dedup_key 去重，定义不一致拒绝；优先级、延迟可用时间、尝试次数、租约 token、续期、过期恢复、指数退避（1秒起，最多60秒）、待执行取消、事件记录均持久化。
SQLite 使用 BEGIN IMMEDIATE；PostgreSQL 路径采用 FOR UPDATE SKIP LOCKED 与数据库时钟。真实 PG 尚未实测。
Worker 仅执行显式注册的 handler；run_once 只处理一次，不提供常驻调度或自动续租。处理器应为纯计算，或返回同数据库事务的业务 effect。任务成功状态、事件与同库 effect 同事务提交。外部副作用必须另行幂等，不保证 exactly-once。
租约过期后旧 token 不可提交。已经完成的任务不可再次提交；重复 enqueue 返回原 ID。失败只记录简短错误代码。事件同毫秒内不保证严格时间先后。
本轮未接入正文提取、OCR、智能规则、HTTP任务中心或权限模型；内部可信调用，不得公开暴露。未实现运行中强制取消、任务保留清理、周期调度、自动心跳与进程沙箱。
## 验证
在 jobs 目录运行 python -m unittest -v test_jobs。
在父目录依照 V0.2.1 指南配置专用空 PG 测试库，执行 Alembic head（0002_jobs），再运行 python jobs/validate_pg_jobs.py。必须显式确认独立测试环境；测试记录保留。真实服务仍未运行。
