# V0.2.4 OCR 持久化候选
独立内部实验，不修改 Core HTTP 服务。enqueue_ocr(queue,sec,user,key,language) 显式入队；run_once(queue,worker,{"ocr_pdf":handler(engine,repo,sec)}) 处理。每页优先使用非空原生文字，仅空白文字层执行 OCR。按文档、版本、内容摘要、语言、页码保存来源和结果，原 PDF 与原生提取缓存不修改。完整且未截断的页集才合并，超限或不完整时回退原生缓存。当前 source() 默认合并英文 OCR，其他语言虽可提交但尚未接入默认查询。必须先具备有效 READY/EMPTY 原生提取缓存。
随后显式 enqueue_index(queue,key,source) 与 run_once(queue,worker,{"index_body":index_handler(engine,source)}) 建立 OCR 感知索引；search(...,source=source) 查询。尚未接入 Core Search、Smart Groups、Smart Rules、See Also/Classify 或前端。旧版本、名称与内容变化检查及租约保护在提交时生效；同库授权检查已测试，跨进程权限竞争尚未验证。
实验限制：16 MiB，20页，每页最多10万字符，合并最多50万字符。原生文字非空即跳过OCR，不支持同页混合区域识别；OCR 空结果不保证页面没有文字。无自动调度、自动续租、重新识别策略、语言质量基准、PDF 搜索文字层写回或批注增强。原生 PDF 处理非安全沙箱，仅可信合成样本，不得公开部署。
运行 python -m unittest -v test_ocr（在本目录）。实际英文图像型 PDF 识别及索引查询通过，其余部分测试使用确定性识别替身。中文识别未实测。正式 Alembic 0004_ocr 离线生成，未实际运行 PostgreSQL。
