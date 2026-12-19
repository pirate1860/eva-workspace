# V0.6.1 高级字段检索与标签管理
新增四个API路径：POST /system/libraries/{lib}/metadata-search；GET /system/libraries/{lib}/tags；POST /system/libraries/{lib}/tags/preview 和 /tags/apply。
字段检索支持text/number/boolean/date，eq/ne、存在/缺失、文本contains、数字与日期有序比较，最多20个条件，all/any组合，可与原布尔正文查询AND组合。字段ID必须属于当前库；缺失值不满足ne；文本contains按既有NFKC/casefold，eq精确。筛选在排序和分页之前完成。最多1000活动文档，limit 100，offset 1000；仍为参考扫描，不是PG索引性能实现。既有搜索与Smart Groups/Rules默认语义不变；尚未把结构化条件持久化进智能分组/规则。
标签清单按活动文档计数，多位置引用不重复计数。精确标签重命名、合并、删除通过预演摘要及事务提交；过期摘要拒绝。最多1000匹配文档，回收站标签保留，层级标签和标签组未实现。无持久化审批记录、ABA检测或跨进程一致性保证。
过渡工作台增加字段筛选（单条件）与标签管理入口；使用真实API，Node语法及ASGI测试通过，真实浏览器未验收。真实PG/S3、React、目标平台、原版及REA/Craft Anything未运行。
