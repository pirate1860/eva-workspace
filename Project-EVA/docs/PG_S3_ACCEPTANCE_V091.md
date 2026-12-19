# V0.9.1 PG/S3 验收准备
本轮实际检测无PG服务端、客户端、psycopg、Docker/Podman、MinIO及连接配置；未连接真实服务。新增system/live_gate_v091.py，仅检查环境及配置，不发起网络请求。validate_live.py 在创建引擎前调用预检，并将assert改为显式条件检查。
验收预检要求EVA_CONFIRM_DISPOSABLE=YES、EVA_PG_URL为postgresql+psycopg且数据库名eva_test_*、明确主机及sslmode=verify-full、HTTPS S3、eva-candidate/test-*专用前缀。配置命名和TLS参数检查不证明实际环境隔离、证书有效或角色权限；实际连接仍需验证。此保护仅适用于validate_live.py，不改变production.py其他入口；迁移前必须人工确认隔离库和对象前缀，禁止使用正式资料。
操作：安装已批准依赖并准备专用测试库、测试桶前缀及证书；在system目录执行python live_gate_v091.py；预检通过后按现有production.py迁移空库流程准备数据库，再执行python validate_live.py。实际冒烟会写入合成文档与对象，保留用于审核，不自动清理。真实冒烟仍不覆盖全部PG/S3发行用例。无需在聊天中提交密码。
本轮8项新增预检及32项历史回归通过；真实PG/S3、正式恢复、并发、网络故障及41项发行验收仍未关闭。下一轮V0.9.2工作台及目标平台验收准备。
