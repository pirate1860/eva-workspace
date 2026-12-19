# V0.9.2 工作台与平台验收准备
新增 apps/eva-workspace/react_candidate/serve_system_candidate.py，使用统一系统 make_app，独立 /react-workspace 与 /assets 路由，保留 /workspace。缺失dist时拒绝启动，限制loopback单worker，禁用代理头；静态资源CSP和no-store。测试采用合成静态文件，不证明实际React构建、业务覆盖或浏览器运行。旧Core托管入口保留兼容，非推荐统一系统入口。
新增 scripts/platform_probe_v092.py，只读记录OS、架构、Python、工具可用性。实际Debian 13 x86_64，Python3.13.5；Windows x86-64与麒麟ARM64均未观察到。Linux探针仅识别ID=kylin，不覆盖其他发行版标识，不代替设备验收。
React离线安装再次ENOTCACHED，未构建。正式环境需批准依赖来源、生成并审核锁文件、干净安装、类型检查、构建及真实浏览器测试。已有dist不等于可信构建。实际目标平台及41项正式用例未关闭。
本轮33项实际测试通过（新增2、历史31）；累计382业务/基础设施测试资产。其余349项未重跑。下一阶段V0.9.3原版行为对照，冻结具体参考版本，区分文档证据与实机证据。
