# V0.9.6 隔离部署准备
本地候选依赖审计：Linux x86-64 / Python 3.13.5；11直接依赖及32包闭包，缺失0、版本不符0。审计脚本需要 packaging（运维工具，非EVA运行依赖），仅评估当前环境默认extras的元数据，不覆盖跨平台、哈希、漏洞及许可证。
constraints-observed-linux-x86_64-py313.txt 是观察版本约束，不是可重复安装锁。实际新建clean及system-site-packages venv均成功但冒烟因SQLAlchemy缺失失败；已有解释器本地ASGI冒烟通过。未下载或安装外部依赖；无可用pip wheel缓存证据；psycopg、postgres、psql、docker、podman、minio未发现。
## 在获准联网的独立测试机上（尚未执行）
使用Python3.13创建venv，使用其python执行以下命令。首先核对批准的软件源及平台适配：
python -m pip download -r experiments/eva-lab/persistence/requirements-lab.txt -c infrastructure/production_candidate/constraints-observed-linux-x86_64-py313.txt -d wheelhouse
python -m pip download alembic==1.18.4 -c infrastructure/production_candidate/constraints-observed-linux-x86_64-py313.txt -d wheelhouse
审核全部wheel摘要、许可证及安全漏洞，形成平台专用哈希锁后离线安装；不使用当前观察清单直接宣称可信构建。安装后执行python -m pip check及python scripts/smoke_local.py。正式PG额外需要审核并锁定psycopg及其binary依赖。
React需独立批准依赖源并生成审核锁文件，运行clean install、typecheck、build及浏览器验收；本版未执行。现有正式服务配置门槛不变，不使用生产数据或凭证做测试。
## 发行判定
本版仅部署准备，无运行代码变更。406项RC历史证据保留，本轮仅本地冒烟重新通过；独立安装失败。11正式门槛OPEN、41正式用例未验收；BLOCKED。下一步在具备依赖仓库、隔离服务及目标设备的环境完成验证。
