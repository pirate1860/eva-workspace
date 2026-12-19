# EVA Integration V0.0.9
本地、单进程实验，不是正式产品。使用非敏感测试数据。
## Windows
安装 Python 3.13（本轮实际测试版本为 3.13.5），在解压后的 Project-EVA 目录打开 PowerShell。
依次运行 `./scripts/setup-eva.ps1`、`./scripts/init-eva.ps1`、`./scripts/start-eva.ps1`。
初始化时输入自选的至少12字符密码，不会预置通用密码。依赖安装需可访问相应软件包源；不修改系统执行策略。若组织策略禁止脚本，请由管理员按批准流程操作。
浏览器打开 http://127.0.0.1:8765/ 。关闭终端前先 Ctrl+C 停止服务。
## macOS/Linux
在项目根目录执行：
```
python3 -m venv .venv
.venv/bin/python -m pip install -r experiments/eva-lab/persistence/requirements-lab.txt
.venv/bin/python apps/eva-server/integration/server.py init
.venv/bin/python apps/eva-server/integration/server.py serve
```
## 数据与限制
默认 local-data/ 下保存 SQLite、CAS、暂存分片。停止服务后可复制整个目录用于实验备份，但尚未执行恢复演练。不要多实例同时打开同一目录。初始化不是全局原子事务，失败后需检查不完整样本环境；勿删除重要资料。禁止将服务绑定公网、局域网或通过代理公开。原型为原生 HTML/JS，非 React 正式产品；令牌仅在页面内存；刷新后重新登录。上传上限32 MiB，浏览器整文件计算摘要、顺序分片，尚无前端重启续传界面。后端仍有历史安全限制。文本预览/编辑按扩展名与替换字符保守限制；缺少正式 MIME 元数据。没有正式搜索、标签、PDF、OCR、AI 或账户管理界面。
本轮 TestClient 运行集成业务链路；未真实监听端口或运行浏览器交互测试；Windows PowerShell 脚本未执行，真实 PostgreSQL/S3 和麒麟未验收。
