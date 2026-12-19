# Workspace Alpha R05
日期：2026-12-15。基线 Workspace Alpha R04，核心 V0.9.10.7 Unified。
React新增PDF高亮/备注标注读取、创建、删除及覆盖层显示；比例坐标输入，页面及修订绑定。新增OCR任务提交、手动刷新任务列表、错误代码及尝试次数展示；OCR使用现有服务器默认语言，不新增语言选择。新增回收站恢复至当前知识库指定分组。未修改后端运行源码。
实际测试：npm run test:state，37/37（新增5项），状态TypeScript编译成功，模拟传输；python -B -m unittest -v test_workspace_alpha_r05（system目录），1/1，7.193秒，真实FastAPI/SQLite及process模式PDF：标注创建/删除、修订冲突、OCR队列执行成功、恢复且保持文档ID。合计38/38，退出码0。累计501项测试资产（454 Python+47 Node），其余463项未重跑。
局限：标注通过数字坐标输入，非拖选或文本选择，覆盖层视觉效果未在浏览器验证；OCR测试使用原生PDF，不是新增图像识别质量测试；任务状态手动刷新，不含取消、重试控制；OCR提交及恢复接口没有服务端expected_revision参数，不能宣称并发CAS。完整React/TSX构建、真实浏览器、跨分组相关跳转、ERT V0.2仍未完成。正式发行BLOCKED。
