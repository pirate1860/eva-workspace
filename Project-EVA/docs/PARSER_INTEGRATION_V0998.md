# V0.9.9.8 独立解析进程接入
复用V098解析候选，统一extract_for_app用于手动GET/POST extraction（未命中缓存时）及自动extract_body。make_app/assemble支持parser_mode=inline/process与parser_timeout(0,60]，CLI --parser-mode process；默认inline，process仅Linux，默认超时12秒。失败不回退inline。既有缓存不自动重建，缓存可能来自旧inline模式。process仍使用相同用户与继承的部分环境变量；不是OS沙箱。512MiB虚拟内存、CPU软5/硬6秒、单文件4MiB、输入16MiB、正文500k字符、禁core。仅覆盖正文提取，不覆盖PDF渲染、OCR、格式预览或外部索引；未接入正式PG CLI配置。无网络/文件系统/进程树隔离，不能处理不可信文档的生产级安全保证。应用仍在同步授权锁内等待子进程。实际测试超时0.001秒后安全失败，自动事件无审批；非恶意操作系统攻击试验。
6新增测试、51既有回归，共57最终实际通过；累计453业务资产（432 Python+21 Node），396未重跑。31表、88路径。工作台手动审批统一、审批性能基准、真实PG/浏览器及正式隔离验收未完成。发行BLOCKED。
