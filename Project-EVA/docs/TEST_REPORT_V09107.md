# EVA V0.9.10.7 Unified 安全集成报告
日期：2026-12-15。基线 V0.9.10.6 Unified。
选择性移植 RC3_04 的 worker_network_rc2.py 及其3项独立测试。PDF子进程在资源限制之后、文档处理之前调用 deny_network；libseccomp不可用或加载失败则子进程失败，父进程返回422，不回退到inline。未替换原业务逻辑、OCR模式来源或审批机制。没有DDL改变。
实际分批测试（目录 infrastructure/production_candidate/system，python -B -m unittest -v）：
- test_worker_network_rc2：3/3，13.183秒
- test_pdf_process_v0910.PDFProcessTests.test_info_render：1/1，4.184秒
- 同模块 test_timeout：1/1，1.048秒
- 同模块 test_invalid_input：1/1，2.464秒
- 同模块 test_actual_mixed_ocr：1/1，6.430秒
- test_mode_jobs_v09104：5/5，8.044秒
合计12/12；全部退出码0。原先联合运行超时40秒，分批成功，不宣称原联合运行通过。原始日志保留（含环境无关的spreadsheet warmup告警，未影响退出码）。
测试资产473（450 Python+23 Node），新增3项；最新候选验证12项Python，其余461项未在最终候选重新执行。此前工作台状态编译及13项Node测试通过，但发生在本次网络模块修改前，不计入最终候选12项。
范围：Linux libseccomp限制创建/连接套接字、相关网络系统调用及io_uring，子进程继承；本地实际中英文OCR及中文全文检索、智能规则审批执行。此机制不是完整沙箱：文件访问仍允许，未验证所有架构、继承描述符、所有绕过路径、恶意本地程序、完整生命周期或父进程异常退出；inline模式不受本模块保护，通用文本解析子进程也未接入。部署需要Linux与libseccomp运行库；未验证其他平台。真实PG/S3、浏览器、全量回归未完成。正式发行BLOCKED。
