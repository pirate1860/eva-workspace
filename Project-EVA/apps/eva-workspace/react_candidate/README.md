# V0.2.7 React / TypeScript Workspace Candidate
源码候选，不是已构建的 React 应用。四栏工作台：知识库与树形分组、文档列表、文本预览/编辑、检查器；包含搜索、智能分组、收藏、回收站、版本列表、登录退出。仅使用已有 Core API。高级元数据、OCR候选、任务中心、外部来源等尚无对应 HTTP 接口，不显示虚假业务数据。
API/state 层独立 TypeScript 严格编译通过；13项 Node 测试使用模拟 fetch，3项 Python 测试实际调用 FastAPI 或静态资源夹具。React TSX 语法解析通过；完整构建实际尝试失败，缺少 React/React DOM/类型定义/Vite；未安装网络依赖，无 lockfile，无真实 React dist，无浏览器验收。
在获准的目标环境进入本目录，执行 npm install、npm run test:state、npm run build；核对生成 lockfile，后续用 npm ci。Python依赖沿用 Core。先初始化独立实验数据目录，再执行 python serve_candidate.py --data <目录>。打开 http://127.0.0.1:8765/workspace；旧工作台仍在 /。同源加载静态资源及 API，不启用跨域，不对外监听。构建缺失时拒绝启动。仅可信实验数据。
会话令牌仅内存，退出清理，401 清理，AbortController 与请求 generation 防止迟到响应覆盖当前选择。保存绑定文档与内容修订；保存期间限制导航。当前服务端仍是 SQLite/CAS；前端请求取消不保证服务器事务取消。编辑冲突后需手工复制草稿并重新载入；未实现合并、自动保存、上传、PDF阅读、任务中心、批量操作界面。API 类型为手工契约，未做运行时 schema 验证。未完成可访问性及目标浏览器测试。
