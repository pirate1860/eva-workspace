# V0.1.7 PDF & OCR
已有 Schema 1–5 数据先停机、离线备份并验证，再执行 server.py upgrade --data local-data，确认 UPGRADE。Schema 0 用 adopt。Python依赖增加 pypdfium2 与 Pillow；OCR另需系统安装 Tesseract 与语言包（未自动安装）。
选择 PDF 后点击 PDF 阅读，使用上一页/下一页导航；双击页面添加矩形备注，OCR按钮识别当前页英文文字。页面交互仅完成代码与语法检查，未实际运行浏览器。API另支持矩形高亮和批注删除；不支持标准PDF批注嵌入、文本选择、高亮工具栏、缩放、历史批注查看或OCR持久化。所有操作保持原始文件不变。
只在本机单实例可信样本环境使用；禁止对外服务或解析不可信文件。
