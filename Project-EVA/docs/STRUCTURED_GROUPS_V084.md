# V0.8.4 字段智能分组
新增 POST /system/libraries/{lib}/structured-groups，GET/PUT /system/structured-groups/{key}。定义包含 name、query、conditions（1–20项）、match（all/any），编辑需expected_revision。复用原Smart Groups表，query字段保存带eva-metadata-v1:前缀的版本化JSON，总长度最多2048字符。原普通智能分组查询语义保留；旧编辑入口拒绝覆盖结构化定义；原结果、列表、删除接口兼容。统一服务按当前字段值、正文及权限动态计算结果，不创建位置引用。独立Core入口不能执行结构化定义。
工作台增加字段智能分组创建及编辑，条件采用JSON数组及字段ID提示，非完整可视化条件编辑器。离线一致性诊断检查定义及字段归属。真实浏览器、正式PG/S3及原版未验收。
本轮不改变标签模型或自动化调度。层级标签、周期/事件规则、阅读细节、中文OCR质量、正式技术栈及目标平台仍为缺口。下一阶段优先证据化验收，不扩大P2范围。
