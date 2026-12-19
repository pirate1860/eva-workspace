# V0.3.1 一致性与恢复指南
沿用 system-030 数据目录标记及31表结构，无新增表或SQL迁移。先离线备份再切换源码，不自动迁移旧Core目录。
- POST /system/jobs/{key}/rebuild：对FAILED、CANCELLED或SUCCEEDED任务显式重建；重新读取当前版本、授权和来源。保留旧记录；同一旧ID及载荷重复请求返回同一新ID。需要再次重建时使用最近一次终止任务ID。非终止任务拒绝。历史无actor索引任务在执行时失败，需显式重建。
- GET /system/documents/{key}/index-integrity：返回VALID/MISSING/STALE/CORRUPT/UNAVAILABLE及特征数量；损坏时搜索回退正文扫描。使用已完成索引任务的重建接口修复。
- python system_integrity.py DATA --offline：离线检查Core文件完整性和部分高级表引用，以及已有投影的当前特征完整性。过期索引为警告，损坏为错误；不自动修复。尚未覆盖全部业务约束、全部OCR页集有效性、所有缺失索引或异常任务载荷。
统一有效正文 provider 已注入系统 /search、智能分组、智能规则、知识推荐及 /system/search；默认旧Core入口保留原行为。真实英文OCR覆盖上述四种Core消费者，规则仅验证预演命中。默认合并英文完整页集；混合语言/同页混合图文及中文识别未验收。
Worker 仍是离线单次执行器，授权边界限单进程锁。没有常驻调度、自动入队、自动修复、跨进程安全承诺或大规模检索性能验证。真实 PostgreSQL/S3、React完整构建、浏览器、目标平台及原版仍待验收。
