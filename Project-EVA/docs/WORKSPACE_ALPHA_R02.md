# Workspace Alpha R02
日期：2026-12-15。基线 Workspace Alpha R01，核心 V0.9.10.7 Unified。
新增单文件分片导入、个人收藏、备注与评分编辑。上传使用Web Crypto SHA-256，1 MiB分片，文件1字节至32 MiB，内存读取整文件，完成后刷新当前分组。依赖安全上下文；未实现断点恢复UI、批量导入、空文件、进度显示或失败会话清理。收藏允许reader；属性仅writer。属性及标签仍为服务端last-write-wins，客户端修订检查不是服务端CAS。原生prompt为临时交互。未修改后端运行代码。
实际测试：npm run test:state，22/22，5项新增；Python -B -m unittest -v test_workspace_alpha_r02（system目录），1/1，2.073秒。真实FastAPI/SQLite上传中文文本、读取、属性、收藏隔离及权限。合计23/23，退出码0。状态层使用模拟传输，非真实浏览器端到端。完整React/TSX构建未运行，浏览器未验收。累计484项测试资产（452 Python+32 Node），其余461项未重跑。ERT未更新。正式发行BLOCKED。
