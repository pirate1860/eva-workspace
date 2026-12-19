# EVA V0.1.1 文档组织
新用户使用原 setup/init/start 流程。已有 V0.1.0 数据：先停止服务，使用 maintenance.py backup 和 verify 完成离线备份，再执行：
```
python apps/eva-server/integration/server.py upgrade --data local-data
```
按提示输入 UPGRADE。旧 schema 0 使用 adopt。禁止覆盖旧版数据或多进程同时操作。
本轮工作台增加新建/移动/改名分组、重命名/移动文档、标签、收藏与备注评分。通过真实 API 访问，浏览器交互仍未验收。
限制：平面标签，非完整标签树；不支持分组复用、删除和跨库移动；副本不继承新增标签、备注、评分；自定义字段、最近访问记录、排序及批量操作未实现。当前仍仅限本地非敏感样本。
