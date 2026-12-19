# V0.1.2 内容处理
首次使用遵循原 setup/init/start；已有 Schema 1 或 2 先停止服务、离线备份并验证，再执行 server.py upgrade --data local-data，确认 UPGRADE。Schema 0 走 adopt。新依赖 pypdf、defusedxml 已加入 requirements-lab.txt。
工作台新增“提取正文”按钮，使用实际 GET 接口显示纯文本和状态；不会渲染原始 HTML 或 PDF。POST /documents/{key}/extraction 可由授权写用户刷新缓存。GET 缓存缺失时临时提取。
仅限非敏感、可信合成样本、本机单实例。同步提取占用服务锁；没有 worker、超时、沙箱、恶意文件安全保证、OCR、PDF页面预览、Office完整保真、外部索引注册或自动更新。外部文件观察函数不暴露 HTTP 路径。正式浏览器、PG/S3、Windows、麒麟和原版仍未验收。
