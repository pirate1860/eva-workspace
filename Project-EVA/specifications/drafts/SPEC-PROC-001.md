# SPEC-PROC-001 内容处理候选规格
输入为当前文档版本的不可变内容及名称。输出 MIME 候选、提取状态及纯文本；按文档、版本、解析器版本缓存，名称变化时不复用旧缓存。GET 读取缓存或临时提取，不写提取缓存；POST 需要写权限并保存结果。原版行为尚未验证。
支持 UTF-8 TXT/MD/CSV/JSON/HTML、文本型 PDF、基础 OOXML Word/Excel 正文。PDF 和 ZIP 使用内容签名；OOXML 依据包内路径识别，不是完整格式验证。HTML 不渲染，不执行脚本；OOXML 不执行宏或公式。图片识别但不 OCR。JSON/CSV 不做语法验证。
限制：输入16 MiB、PDF 100页、输出50万字符、ZIP 2000项/32 MiB声明展开量/单项8 MiB。限制不能替代进程隔离、资源配额或恶意文档防护。状态 READY/EMPTY/TRUNCATED/UNSUPPORTED/TOO_LARGE/ENCRYPTED/FAILED。外部文件仅可信操作者只读指纹实验，未接入文档生命周期或网络 API。
