# V0.1.5 智能规则
已有 Schema 1–4 数据先停机、离线备份并验证，再执行 server.py upgrade --data local-data，确认 UPGRADE。Schema 0 使用 adopt。仅限本机非敏感样本。
工作台智能规则入口可创建标签添加/移除、评分规则，选择已有规则并预演，确认后执行。页面交互未实测。API另支持指定源/目标分组的同库移动及修改定义。
例：条件 `tag:研究 AND NOT tag:已整理`，动作 add_tag，值 已整理。
API: POST /libraries/{lib}/rules 创建；GET 同路径列表；PUT /rules/{key} 修改；POST /rules/{key}/preview 生成 run_id 和 preview_digest；POST /rules/{key}/execute 提交这两个字段；GET /rules/{key}/runs 查看完成记录。若计划改变需重新预演。相同已完成请求不重复写入。
自动触发、定时、规则删除、启停、失败历史、撤销和多动作未实现。待执行记录无过期清理；不可公开部署。
