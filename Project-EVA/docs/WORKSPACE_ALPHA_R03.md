# Workspace Alpha R03
日期：2026-12-15。基线 Workspace Alpha R02，核心 V0.9.10.7 Unified。
新增PDF阅读器、页码切换、正文提取预览及See Also/Classify。PDF使用认证PNG接口、版本绑定、Blob URL释放、导航清理；图像响应仅校验类型/大小/签名，不等于完整PNG解码验证。正文提取检查版本及长度。默认TF-IDF算法，显示共同词、分类示例、语料可用情况。分类必须显式确认、当前推荐、当前修订及写入权限，后端重算推荐并增加位置。相关文档仅可在当前列表内直接打开；跨分组跳转未实现。PDF标注、OCR入口、批量导入未接入。未修改后端运行代码。
实际测试：npm run test:state，29/29，7项新增（较R02），状态TypeScript编译成功，模拟网络传输。真实FastAPI/SQLite测试：test_cross_library.CrossLibrary.test_classify_additive_and_repeat、test_classify_reject_stale_and_scope（2/2，3.384秒）；test_pdf_process_v0910.PDFProcessTests.test_info_render、test_workspace_alpha_r01、test_workspace_alpha_r02（3/3，8.411秒）。合计34/34，退出码0。后端分类测试含正文提取、原始内容及位置保留、重复请求、权限和版本限制。未完成完整React/TSX构建及真实浏览器端到端；Blob图像实际显示未验证。累计491项测试资产（452 Python+39 Node），其余457项未重跑。ERT未更新。正式发行BLOCKED。
