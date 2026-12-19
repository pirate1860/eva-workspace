# V0.6.3 智能规则深化
规则 action 支持原单对象或1–8项有序数组。仅 add_tag/remove_tag/set_rating/move；不支持任意脚本或删除原件。组合动作预演记录标签、评分、位置的前后状态，并在事务内提交。既有单动作预演和历史收据兼容。
新增 POST /system/rules/{key}/schedule，参数 run_id、preview_digest、delay_ms（0–86400000）；GET /system/rules/{key}/scheduled；POST /system/rules/{key}/scheduled/{job}/cancel。计划绑定已持久化的预演及发起人；同一收据重复排队使用相同任务键。已执行收据再次排队拒绝；同一计划与手动执行共享收据，避免重复修改。到期重新校验权限、当前规则与预演。任务完成和动作/收据同事务提交。失败不自动重试；恢复备份取消未完成任务。取消不撤销已完成动作。
需启动现有自动化Worker或离线执行work-once；不是周期调度，也不支持文档事件触发规则。单进程安全锁约束不变，跨进程一致性未验收。计划列表最多扫描2000条、返回100条；错误码为通用状态。过渡工作台新增组合及定时入口，动作数组使用JSON，未实际操作浏览器。
正式PG/S3、React、目标平台、原版及REA/Craft Anything未实际验收。
