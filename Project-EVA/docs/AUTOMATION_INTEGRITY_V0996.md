# V0.9.9.6 自动化链完整性
实际OCR环境：tesseract 5.5.0。使用合成扫描PDF，原生正文EMPTY，实际识别EVA ARCHIVE，事件查询body:ARCHIVE匹配，单文档审批执行添加reviewed，完整性检查通过。
离线诊断新增event_review上游extract_body身份、actor/document_id/revision/name一致性、auto_ocr子任务身份及来源、成功终态依赖检查，以及待审批scope与事件来源一致性检查。旧无显式依赖或无scope历史记录仍兼容，不能因此视为完整新证据；检查并不证明所有历史内容真实。新增3项测试含真实英文OCR、提取来源篡改及scope篡改。最终50项通过（3新增、47历史），444累计业务资产（423 Python+21 Node），394未重跑。31表、88路径不变。仅本地SQLite单进程；未验证中文OCR事件质量、真实PG并发或浏览器。审批来源查询优化未完成，仍为历史扫描；未修改运行时事件处理或UI。正式发行BLOCKED。
