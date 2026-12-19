# V0.2.6 Advanced Document Management
独立内部候选，未接入 Core HTTP 或工作台。Advanced(db,repo,sec) 提供：
- define(user,library,name,kind)：库内定义文本、数字、日期、布尔字段；名称区分大小写，定义不可修改或删除。
- preview(user,field,document_ids,value) 与 apply(...,expected_digest)：最多100个同库活动文档，预演摘要绑定用户、字段、目标值、文档内容修订和字段 generation；None 清除字段，保留 tombstone 防止 ABA。提交重新计算摘要和权限，任何异常整批回滚。摘要是冲突检测而非签名、授权令牌或持久审批；成功后重复提交旧摘要可能冲突，不保证请求幂等。
- read(user,document)：返回字段ID到值映射；多位置共享文档值，独立副本默认不继承。
- name_version(user,document,revision,name,note)：每个版本一个可替换标签及备注，不改变内容；无单独并发版本号。
- history(user,document)：读取版本摘要及命名信息。
- restore_version(user,document,revision,expected)：验证历史对象摘要，以历史内容创建新的修订（即使摘要相同），保持旧版本和逻辑身份。原始对象不改写。
数值限定绝对值1e15以内的有限整数或浮点，不是精确十进制定点；日期严格 ISO YYYY-MM-DD；文本最长4096字符；元数据不进入现有全文索引。独立的 SQLite BEGIN IMMEDIATE / PG 文档行锁候选。授权仍依赖 Core 单实例锁，未验证跨进程权限竞争。字段与文档表之间的跨元数据引用由应用校验，尚未建立所有数据库外键。没有业务审计、字段搜索、重复文档增强、批量删除移动、版本保留策略或独立备份恢复。
运行 python -m unittest -v test_advanced。Alembic 0006_documents 离线生成；真实 PG/S3 未运行。仅可信内部实验。
