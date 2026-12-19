# V0.8.0 部署预检与发行门槛
在工程根目录执行：
- `python scripts/release_preflight.py --profile local`：检查清单所列文件摘要、Python版本与依赖存在性；0代表可尝试本地冒烟，不代表可发行。
- `python scripts/smoke_local.py`：临时隔离知识库实际ASGI登录、创建、自动处理、检索及工作台路由；不接触用户资料。
- `python scripts/run_system_regression.py`：运行已知352项业务套件，需Node及tsc；本轮新增的统一运行器尚未完整执行，V0.7.0已分别全量执行。
- `python scripts/release_preflight.py --profile release`：固定拒绝发行（退出码2），列出11项待审核门槛。预检不接受自填PASS作为正式认证；后续需实际验收报告与人工审批机制。
正式候选仍使用system/production.py的隔离PG/S3入口，须按PRODUCTION_V034.md配置。无真实服务不执行迁移。预检不会连接外部服务或输出环境变量值。仅核对清单所列文件，不验证签名、未列出文件、供应链真实性或依赖版本兼容性；不自动安装。旧本地启动脚本仍为Core入口，统一系统请使用server_system.py。正式对外部署尚未批准。
