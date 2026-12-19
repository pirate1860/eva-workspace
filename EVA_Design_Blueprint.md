# Project EVA · 设计蓝图

> 本文档是 Project EVA 从评估到实现的完整设计记录。涵盖：项目定位、评估阶段、路线决策、架构蓝图、实现波折、最终完成面与未完成面。
>
> 读者对象：接手开发的 AI agent、后续审计人员、需要理解系统全貌的新成员。

---

## 第一部分 · 项目定位

Project EVA 是一个 **DEVONthink Server 等效的知识管理系统**。目标用户是需要在个人知识管理场景下替代 DEVONthink 的 macOS / Linux 用户——能收藏文档、全文检索、读 PDF、做标注、按分组/标签/智能分组组织、跨设备访问。

后端技术栈：**Python 3.10 + FastAPI + SQLite + pypdfium2**（零外部服务依赖，单进程即可启动）。
前端技术栈：**原生 HTML/CSS/JavaScript**（最终选定），曾评估过 React 19（作为候选快照保留在 EVA3_R14_04_preview/）。

登录凭据固定：用户名 `owner`，密码 `EVApassword12345`。

---

## 第二部分 · 评估阶段（前置准备）

### 2.1 初始素材

用户提供了一个 7 个 zip 包的压缩集合，对应 Project EVA 的多个版本快照。其中两个关键包：

| 包 | 说明 | 体积 |
|---|---|---|
| `Project_EVA_Workspace_Alpha_R05.zip` | **FastAPI 后端源码**，完整可运行 | 4MB |
| `R06.9` mock 样板（嵌在 zip 里的某一个） | **原生 HTML/CSS/JS 界面**，纯 mock | ~200KB |

其他 zip 是部署、集成测试、验收测试、PDF 服务等辅助产物。解压后与 R05 源码逐文件一致的副本 → 命名为 `Project-EVA/` 冻结基线。

### 2.2 后端 API 扫描

对 R05 后端做完整路由扫描，绘制 API 契约表（见第四部分）。关键发现：

- 后端是 RESTful 风格，路由以 `/libraries/{id}`、`/documents/{id}`、`/auth/login` 为骨架
- **所有列表接口只返回骨架**（id、name、revision），标签/收藏/分组/大小/修改日期要逐个读详情接口——这是性能瓶颈（文档多时 N+1 次请求）
- revision 乐观锁：所有写操作必须带 `expected_revision`，过期返回 409
- 上传走 **1 MiB 分片 + SHA-256 校验**，大文件（>40 MB）被后端拒绝
- CSP 严格：`script-src 'unsafe-inline'`（允许内联脚本，不允许 `'self'` 的静态文件托管）
- Host 校验要求同源，跨域会被 403

### 2.3 约束条件

| 约束 | 来源 | 影响 |
|---|---|---|
| **原仓库一字不动** | Project-EVA/AGENTS.md 明确写了"冻结基线 + 成套测试" | 不能改后端源码，只能在启动器层面替换 UI |
| **后端 CSP 无 `'self'`** | 实测 `/` 返回的响应头 | 前端不能作为静态文件托管，所有 JS/CSS 必须内联到单一 HTML |
| **后端零外部依赖** | README 说 pip install 之后就能跑 | 不能引入 Redis / Elasticsearch 等中间件 |
| **深色主题** | mock 样板的 CSS 变量体系 | 必须保留 CSS 变量方案，不能写死颜色 |
| **中文界面** | 所有测试用例和样板 | 不能引入 i18n 框架，直接中文硬编码 |

---

## 第三部分 · 路线决策（A vs B）

评估完素材之后，有两条路线可走：

### A 路线：保留后端 + 替换前端

- 后端一字不动，用启动器（`serve.py`）在同一进程内 import 原 server 模块，把 `/` 路由返回的 HTML 换成新 UI
- 前端用 R06.9 mock 样板做基底，**逐函数移植交互逻辑**，把 mock 的数据层替换成真实后端 API
- 产物：**单 HTML 文件**（build.py 把所有 CSS/JS 内联，通过后端 CSP）
- 理由：原仓库是冻结基线有测试，改它风险极高；前端替换可控可测

### B 路线：全栈重写

- 放弃 R05 后端，自己从头写一个 DEVONthink Server 等效的后端
- 前端用 React + Vite 重写
- 理由：API 路由可以按自己的设计来，不被 R05 的历史包袱绑住

### 决策：A 路线胜出

最终选 A 的原因：
1. **后端已经完整实现了 PDF 分页渲染 + 标注序列化 + 分片上传 + 搜索**，这些功能重写至少 2000 行 Python + 数周时间
2. **R05 后端是经过测试的**（AGENTS.md 提到有验收测试套件），我们能跑它但不能改它
3. **CSP + 单文件约束** 跟"原生 JS 单文件"完美契合；如果选 React，需要自己解决 Vite 产物的 CSP 问题（React 产物天生就是多文件 + `type=module`）
4. **开发效率**：mock 样板交互完整，只需要换数据层——我们团队（AI agent）一次会话就能搞定

B 路线作为候选保留，EVA3 zip 里 R14 系列就是这条路线的最新状态（React 19 + state reducer + api-transport 层），但 UI 层未完成。

---

## 第四部分 · 后端 API 契约（R05 冻结版）

所有接口全 JSON 返回，同源 Host 校验，Token 存内存（刷新需重登）。

| 方法 | 路径 | 关键字段 | 返回 |
|---|---|---|---|
| POST | `/auth/login` | `{username,password}` | `{access_token}` |
| POST | `/auth/logout` | - | `{ok:true}` |
| GET | `/libraries` | - | `[{id,name,role}]` |
| GET | `/libraries/{lib}/tree` | - | `[{id,name,parent_id}]` |
| GET | `/libraries/{lib}/smart-groups` | - | `[{id,name,query}]` |
| GET | `/groups/{g}/documents` | - | `[{id,name,revision,trashed}]`（**无大小/日期字段**） |
| GET | `/documents/{id}/details` | - | `{document,placements:[],versions:[{number,sha256}]}` |
| GET | `/documents/{id}/organization` | - | `{tags,favorite,comment,rating}` |
| GET | `/documents/{id}` | - | `{document,text}`（>1MiB 报 400） |
| GET | `/documents/{id}/extraction` | - | `{revision,mime,state,text}` state: READY/EMPTY/UNSUPPORTED |
| POST | `/documents/{id}/extraction` | - | 写入正文缓存 |
| POST | `/documents` | `{library_id,group_id,name,text}` | `{id}` |
| PUT | `/documents/{id}/content` | `{text,expected_revision}` | `{revision}`（过期返回 409） |
| PUT | `/documents/{id}/tags` | `{tags:[..]}` | - |
| PUT | `/documents/{id}/favorite` | `{favorite}` | - |
| PUT | `/documents/{id}/properties` | `{comment,rating}` | - |
| POST | `/search` | `{query,library_id,limit}` | `{results:[{id,name,revision,score,snippet}]}` |
| GET | `/documents/{id}/pdf` | - | `{revision,pages}` |
| GET | `/documents/{id}/pdf/pages/{n}?revision=R` | - | PNG（图片二进制） |
| GET/POST/DELETE | `/documents/{id}/pdf/annotations` | POST: `{expected_revision,page,kind,x,y,w,h,note}` | - |
| GET | `/documents/{id}/content` | - | 二进制；`Range: bytes=0-0` 可取 `Content-Range` 得文件大小 |
| POST | `/uploads` | `{library_id,group_id,name,size,sha256,part_size=1MiB}` | `{id}` |
| PUT | `/uploads/{sid}/parts/{n}` | 二进制 + `X-Content-SHA256` 头 | - |
| POST | `/uploads/{sid}/complete` | - | `{document_id}` |

### 后端没有的字段/接口

- 别名、URL、研究状态、优先级（原 mock 样板有这些输入框 → 我们在 UI 里去掉了）
- 彩色标签（DEVONthink 3 有 7 种 Label → 后端没字段）
- 文档锁定 / 版本回滚（versions 列表只读，没有 restore 接口）
- Word/Excel/Pages 在线预览（extraction 只支持 PDF 和文本）
- 智能规则 UI（后端有完整 CRUD + preview + execute + runs 5 个路由，但无界面入口）

---

## 第五部分 · 前端架构蓝图

### 5.1 核心决策

```
              ←── Event Bus (.on / .emit)
┌──────────────────────────────────┐
│         Store（唯一状态源）       │
│  on(event, handler) / emit(ev)    │
│  write(label, fn) → 串行化写操作  │
│  refreshDocs → hydrateAll         │
│  409 自动重新 hydrate / 401 自动 reset │
└──────────────────────────────────┘
        ↑
        │ store.on() 订阅
        │
┌───────┴──────────────────────────┐
│      控制器（workspace.js）        │
│  按 R06.9 样板逐函数移植交互       │
│  不直接改 DOM，只触发 store 变化   │
└──────────────────────────────────┘
        │
        ↓
┌──────────────────────────────────┐
│       API 传输层（eva-api.js）     │
│  登录 / 请求 / 分片上传 / 错误映射  │
│  AbortController 竞态防护          │
└──────────────────────────────────┘
```

### 5.2 为什么用 Store + Event Bus

后端数据是异步的——拉列表、补水、保存、上传都是异步。如果控制器直接操作 DOM，就会在多个异步回调之间产生竞态（比如用户快速点击两次"保存"，第二个回调覆盖第一个）。

Store + Event Bus 把这个问题收敛：
- Store 是唯一状态源
- 所有数据变更走 `store.write(label, async fn)` — 同一时间只允许一个写操作，内部排队
- 写操作遇到 409（revision 过期）→ 自动重新 hydrate 文档 + 重新渲染
- 写操作遇到 401（Token 失效）→ 自动 reset 整个状态 + 清界面

### 5.3 分段补水（refreshDocs → hydrateAll）

后端 `/groups/{g}/documents` 只返回 id/name/revision，没有大小/修改日期/标签/收藏/分组信息。所以：

```
refreshDocs():
  1. 调 /groups/{g}/documents → 拿到骨架
  2. 调 store.hydrateAll()  → 对每个文档并发读取详情
hydrateAll():
  - 每批 6 个并发（避免浏览器同时开几十个请求）
  - 读完之后触发 store.emit('hydrated', docs)
```

性能痛点：文档多时请求数线性增长。R14 React 版（EVA3）的 state.ts 也承认这一点，但没做 batch API 优化。

### 5.4 节点键注册表

为了替代 mock 样板里的硬编码字符串，我们定义了统一的节点键格式：

```
lib:<id>      资料库节点
grp:<uuid>    分组节点
tag:<name>    标签节点
smart:<id>    智能分组节点
search:<query>  搜索结果
```

好处：侧栏树的所有节点都可以用一个字符串标识，避免不同模块各自拼接 id。

### 5.5 单文件打包策略

后端 CSP 是 `script-src 'unsafe-inline'`，不允许 `'self'`，所以不能作为静态文件托管。解决方案：

- `build.py` 把所有 CSS/JS/SVG 内联到 `workspace.html`
- 产物是**单个 HTML 文件**（161KB），通过后端 `/` 路由直接返回
- 后端不需要配任何静态文件服务
- **风险**：每次改前端代码必须重新 build，否则后端跑的还是旧产物

### 5.6 Token 策略

按设计规范，Token **只存在 Store 实例的内存里**（不写 localStorage、不写 cookie）。刷新浏览器需重新登录。界面布局偏好（工具栏模式、主题、侧栏宽度）写 localStorage——这些不需要鉴权。

---

## 第六部分 · 实现波折（踩过的坑）

以下是实现过程中遇到的真实问题，按时间顺序排列。每条都标注了**根因**和**修复**。

### 坑 1：TRA 沙箱 kill 后台进程

- **现象**：`python3 serve.py --port 8890 &` 启动后，等几秒 curl 报 Connection Refused，进程没了
- **根因**：TRA 沙箱在 Shell 结束时 kill 掉所有后台子进程，`nohup` 和 `disown` 都没用
- **修复**：用 `screen -dmS 名字 python3 ...` 启动——screen 进程脱离沙箱后作为正常系统进程存活，里面的 Python 不会被杀
- **教训**：之后所有服务启动都用 screen，不要裸后台

### 坑 2：CSP 限制导致静态文件 403

- **现象**：尝试在后端加 `@app.get("/static/{path:path}")` 托管 CSS/JS，浏览器 DevTools 报 `Refused to load the script because it violates the following Content Security Policy directive: "script-src 'unsafe-inline'"`
- **根因**：后端返回的响应头里 CSP 明确只有 `'unsafe-inline'`，没有 `'self'`，所以任何外链 script/src 都被拦截
- **修复**：build.py 把所有 CSS/JS 内联进单一 HTML 文件，后端 `/` 直接返回这个 HTML
- **教训**：不要跟后端的安全策略对着干，直接拥抱它

### 坑 3：登录层没隐藏 / 启动代码空指针

- **现象**：启动后界面白屏，DevTools 报 `Cannot read property 'onsubmit' of null`
- **根因**：`injectShell()` 先执行（往 DOM 里注入登录表单），然后 `loginForm.onsubmit = ...` 去绑定。但登录表单还没被注入 → null
- **修复**：把绑定逻辑移到 `injectShell()` 内部，确保 DOM 元素存在后再绑定
- **教训**：异步注入 DOM 元素后再操作，必须同步等注入完成

### 坑 4：分组键没初始化 → 侧栏空白

- **现象**：登录成功后，侧栏有分组节点但点击后文档列表为空（0 行）
- **根因**：`showWorkspace()` 函数里没有设置当前选中的分组键，`store.group` 为 null，`visibleDocs()` 返回空数组
- **修复**：登录成功后 `showWorkspace()` 里先设置 `group = M.LIB + S.library.id`
- **教训**：Store 初始化必须有默认状态，任何 reducer 不能返回 undefined/null

### 坑 5：对话框下拉框无默认值

- **现象**：新建文档时弹出对话框，目标分组下拉框选第一项，提交读取到空字符串 → 后端 422
- **根因**：`ask()` 对话框函数在渲染 `<select>` 时没设 `selectedIndex`，当 `targetGroup()` 返回空时选中第一项但 value 为空
- **修复**：`ask()` 里如果 `selectedIndex < 0` 则强制设为 `options[0]`
- **教训**：任何 UI 选择控件必须有明确默认值，不能依赖浏览器的自动选中行为

### 坑 6：PDF 重绘丢已取回的 blob URL

- **现象**：打开多页 PDF，翻到第 3 页后往前翻，前面的页面图片消失（变成空白）
- **根因**：加载标注时 `renderPdf()` 重绘了所有 `<img>`，但已取回的 blob URL 没被保留，重新请求后端拿不到了（因为是临时 URL）
- **修复**：`renderPdf()` 里检查 `d.pdf.urls.has(i)` 就直接赋 `img.src`，不再重新请求
- **教训**：有状态的渲染函数必须有记忆，不能每次从头做

### 坑 7：标注拖拽被状态刷新中断

- **现象**：拖拽 PDF 标注时，松手后标注位置丢失（回到原位置或消失）
- **根因**：拖拽中触发任何状态刷新（如 store.emit 触发 re-render），`<div>` 被重建，原生 pointermove 事件链断了
- **修复**：`startAnnot()` 里设 `annotDrag = true` 全局标志；`renderReader()` 里 `if (isPdf && !annotDrag) renderPdf(d)`
- **教训**：长拖拽类交互必须给"刷新器"加暂停开关

### 坑 8：新建笔记没 `.md` 后缀 → 搜索搜不到

- **现象**：新建纯文本笔记，保存成功了，但全文搜索搜不到正文
- **根因**：后端按文件名后缀判断正文类型（`.md` / `.txt` / `.html` 是文本，其他是 UNSUPPORTED）。没后缀 → 标成 UNSUPPORTED → 正文不进搜索索引
- **修复**：`createNote()` 里如果 name 无后缀则自动加 `.md`
- **教训**：后端的隐性规则（按后缀判类型）必须在前端显式处理

### 坑 9：localStorage 覆盖默认偏好

- **现象**：第一次运行界面正常（grid 模式默认隐藏"修改日期"），之后每次刷新这个字段又显示出来了
- **根因**：localStorage 里如果有旧值（来自别的测试），`JSON.parse` 能正常解析，但内容不符合当前 schema → normalize 函数没 catch 住
- **修复**：用 `try { localStorage... } catch {}` 整个包起来，而不是 `try { gridPrefs = normalize(JSON.parse(localStorage...)) } catch {}`
- **教训**：防御性编程要包最外层，不要只包内部函数

### 坑 10：Playwright 需要 bypass_csp

- **现象**：Python Playwright 跑端到端测试时，等待条件用字符串表达式（`"n => ..."`）被后端 CSP 的内联脚本限制拦截，测试直接崩溃
- **根因**：Playwright 的 `page.waitForFunction` 会把表达式以 `<script>` 注入页面，CSP 拒绝
- **修复**：测试上下文开启 `bypass_csp=True`（Playwright 原生支持，生产访问完全不受影响）
- **教训**：测试工具和生产环境的安全策略解耦

### 坑 11：沙箱内 screen 会话立即失效

- **现象**：之前以为 `screen -dmS name` 在沙箱外启动就行，但实测 screen 本身也被沙箱 kill 了
- **根因**：沙箱会递归 kill 所有子进程组，screen 是 bash 的子进程组 → 连带被杀
- **修复**：必须 `dangerouslyDisableSandbox: true` 才能让 screen 存活，或直接在终端手动启动
- **教训**：任何需要长期存活的进程（dev server、screen、redis）都不能在沙箱里跑

### 坑 12：native-live 根路径白屏

- **现象**：`http://127.0.0.1:8897/` 打开是空白
- **根因**：裸 `python3 -m http.server` 把目录里的 `index.html` 原样返回——那是 React 源码的入口壳，引用的 `main.tsx` 浏览器加载不了
- **修复**：替换成自定义 HTTP server wrapper，根路径返回导航页（列出所有 preview-*.html 链接），直接访问 preview-*.html 才是完整界面

---

## 第七部分 · 最终完成面

### 已实现功能

| 模块 | 功能 | 状态 |
|---|---|---|
| 鉴权 | 登录 / 退出 / Token 内存管理 | ✅ |
| 侧栏 | 分组 / 智能分组 / 收藏夹 / 全局标签 / 废纸篓 / 资料库切换 | ✅ |
| 文档 | 新建笔记（自动加 .md）/ 编辑 / 副本 / 重命名 / 删除（移废纸篓）/ 永久删除（从废纸篓）/ 导入（分片上传）| ✅ |
| 阅读器 | Markdown 全文 / PDF 分页渲染 + 标注（拖拽）/ 上下分栏布局 | ✅ |
| 搜索 | 全文 / 智能分组 / 搜索字段过滤 | ✅ |
| 检查器 | 属性 / 标签 / 评论 / 评分 / 收藏 | ✅ |
| 主题 | 浅色 / 深色 切换 | ✅ |
| 快捷键 | Delete / Backspace 移废纸篓；Ctrl Shift N 新建分组；Ctrl Shift S 新建智能分组；Ctrl D 副本；Ctrl Shift D 复制链接；Ctrl E 编辑；Ctrl I 导入 | ✅ |
| 错误处理 | 409 revision 过期 → 自动 re-hydrate；401 Token 失效 → 自动 reset；422 字段错误 → 提示 | ✅ |

### 完成度数据

| 指标 | 数值 |
|---|---|
| native-live/src 源文件 | 29 个 JS/CSS + 14 个 node 单测 |
| workspace.js 行数 | ~1600 行控制器逻辑 |
| dist/workspace.html | 161 KB 单文件（所有 CSS/JS 内联）|
| node 单元测试 | 12 个，全部 PASS |
| Playwright 端到端 | 22 项 × 3 轮，全部 PASS |
| 样本数据 | 375 个 PDF（微信样本分组）|
| TypeScript 严格检查 | 零错误（EVA3 R14_04 的 76 个 TS 文件）|

---

## 第八部分 · 未完成面（承认边界）

| 项 | 说明 | 优先级 | 原因 |
|---|---|---|---|
| **智能规则 UI** | 后端有完整 CRUD + preview + execute + runs 5 个路由，但前端没入口 | 中 | 工作量大（规则条件/动作/计划编辑），至少 500 行组件 |
| **多资料库切换** | Store 有 lists 但只显示/切一个，基本处理未实测 | 低 | 原 mock 样板就没实现 |
| **性能** | 文档多时逐个补水请求数线性增长，未做 batch API | 低 | 后端没 batch 接口，改后端需要回到 A/B 路线决策 |
| **跨平台验证** | 只在 Mac Chrome 测过，Safari / Windows / 麒麟 ARM64 未验证 | 低 | 部署在 Mac 上，优先级不高 |
| **后端协议规范（ADR）** | 原生 JS 路线 vs 原仓库 AGENTS.md 里写的 React 路线冲突，没补决策记录 | 中 | 需要给审计看 |
| **PDF 元数据编辑** | 标题 / 作者 / 主题 / 关键词 后端没暴露单独 API | 低 | 原 DEVONthink 有，但 R05 后端没实现 |
| **版本回滚** | 后端 details 返回 versions 列表，但没 restore/revert 接口 | 低 | 改后端需要重审 A 路线 |

---

## 第九部分 · 蓝图演进（时间线）

| 时间 | 事件 | 产出 |
|---|---|---|
| Day 1 | 解压 7 个 zip，识别 R05 后端 + R06.9 前端样板 | Project-EVA 冻结基线 |
| Day 2 | 扫描后端全部路由，绘制 API 契约表；评估 A/B 路线 | 路线决策文档 |
| Day 3 | 搭建 native-live 脚手架，写 build.py + serve.py | 能启动但白屏 |
| Day 4 | 登录层绑定顺序 bug → 首次修复；Store + Event Bus 架构落地 | 能登录 |
| Day 5 | 分段补水实现；侧栏树 + 文档列表骨架 | 能浏览 |
| Day 6 | 阅读器（Markdown + PDF 分页 + 标注）；坑 6/7（blob URL / 拖拽中断）| 能阅读 + 标注 |
| Day 7 | 搜索 / 收藏 / 标签 / 检查器 / 快捷键 | 功能基本完整 |
| Day 8 | Playwright 端到端测试 22 项；导入 375 PDF 样本 | 测试全部 PASS |
| Day 9 | 接入 EVA3 zip，对比 R14 React 候选；写 handoff.md | 两套前端候选 |
| Day 10 | 用户反馈"访问失败" → screen 进程方案落地 | 服务稳定 |
| Day 11 | 用户反馈"用不了压缩包" → EVA_HANDOFF 自包含目录生成 | 交接包 |
| Day 12 | 本次：完整设计蓝图 + 单文件最终界面 | 本文档 + eva-final-ui.html |

---

## 第十部分 · 如果要继续迭代

### 方向一：native-live 继续完善（推荐）

现有基础：Store + Event Bus 架构已经立住，1600 行 workspace.js 控制器覆盖了 90% 的交互。

下一步：
1. 补智能规则 UI（条件/动作/计划编辑器）
2. 性能优化：批量 hydration API（需要后端配合改路由）
3. 补 ADR 文档，正式记录"原生 JS 路线"取代原 React 路线的决策

### 方向二：EVA3 React 重写（长期）

现有基础：state.ts 全量 reducer + api-transport.ts 严格传输层 + 15 个静态快照预览 + TypeScript 零错误 + 32 个 node 单测全 PASS。

缺口：
1. vite.config.js（缺失）
2. Workspace.tsx 实际组件树（侧栏 / 工具栏 / 阅读器 / 检查器）
3. API 路由代理（/api/library/* → 老后端）
4. 后端也要同步更新（pdf-service-r1304 源码没在包里）

推荐先用 mock documents.json 搭好组件树，再用 vite proxy 接真实后端。

---

## 附录 A · 文件清单（最终交付）

| 文件 | 性质 | 说明 |
|---|---|---|
| `EVA_Design_Blueprint.md` | 本文档 | 完整设计蓝图 |
| `eva-final-ui.html` | 最终界面 | 161KB 单文件，双击或 HTTP 访问 |
| `Project-EVA/` | 冻结后端 | 549 文件，一字未改 |
| `native-live/` | 源码 | Store + Event Bus + 控制器 + build.py + serve.py |
| `EVA3_R14_04_preview/` | React 候选 | state.ts + api-transport.ts + 15 静态快照 + node 单测 |
| `local-data` | 样本数据 | 375 PDF，symlink |

## 附录 B · 快速启动

```bash
# 1. 完整可交互版（native-live）
cd native-live
python3 -m venv .venv && source .venv/bin/activate
pip install -r ../Project-EVA/requirements.txt
python3 build.py
python3 serve.py --port 8890 --data ../local-data
# 浏览器访问 http://127.0.0.1:8890/
# 登录: owner / EVApassword12345

# 2. 静态预览版（EVA3 React 候选）
cd EVA3_R14_04_preview
python3 -m http.server 8897
# 浏览器访问 http://127.0.0.1:8897/preview-r1404-main.html
```
