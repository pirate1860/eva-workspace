# V0.6.2 阅读预览
新增 GET /system/documents/{key}/preview?revision=N，返回结构化纯文本块，检查权限、活动文档与版本。Markdown支持标题、列表项、围栏代码和段落；不执行原始HTML、链接、图片或脚本，不是完整CommonMark渲染器。Office使用既有DOCX/XLSX正文提取，不保留分页、公式计算、图表、样式、PPTX或旧版Office；不是Office编辑器。限制16MiB输入、100000字符、2000块。浏览器使用转义文本呈现。
PDF阅读对话框新增页码跳转、中英文OCR选项、矩形拖选高亮/备注、删除批注；批注查询支持可选revision，旧接口兼容。批注为版本绑定的独立数据，不写入原PDF。OCR仍为手动页级结果或既有持久OCR任务；中文质量未实测。没有真实文字选区、缩略图、连续滚动、全文命中定位或标准PDF批注导出。
JavaScript语法、ASGI、合成OOXML/PDF及既有回归通过；未实际操作浏览器，不能证明拖选交互正确或安全渲染已获浏览器验收。Native PDF解析未沙箱化。真实PG/S3、React构建、目标平台、原版及REA/Craft Anything未验收。
