# EVA V0.9.10.6 Unified 专项报告
日期：2026-12-15。基线 V0.9.10.5 Unified。
新增：启动时不兼容待审批凭证撤销与audit_events记录同事务提交。仅CAS实际更新一行时写入审计；actor为空（系统行为），action=approval_mode_revoked，target=run_id，outcome=ok。没有DDL变更，不改变手工撤销或恢复机制。
实际命令：python -B -m unittest -v test_approval_mode_v09103 test_mode_jobs_v09104
工作目录：infrastructure/production_candidate/system
结果：8/8通过，12.316秒，退出码0。新增1项，历史7项。重复启动及模式往返仅产生一条自动撤销记录。旧审批不复活；OCR与索引恢复回归通过。
累计业务测试资产470（447 Python+23 Node）；其余462项未在本候选重跑。
局限：SQLite单实例启动；尚未验证事务故障注入、并发启动、真实PG/S3；审计不含旧/新解析模式字段；启动仍扫描历史非空结果，损坏JSON可能阻止启动。RC3网络限制及生命周期未移植，真实浏览器受阻。正式发行BLOCKED。
