# Workspace Alpha R04
日期：2026-12-15。基线 Workspace Alpha R03，核心 V0.9.10.7 Unified。
新增React文档位置管理：move、replicate、duplicate、remove。来源/目标限定当前已加载分组，文档身份与修订客户端校验；reader不开放写操作，独立副本与移除位置有确认。移动与引用后导航至目标分组，副本尝试选择新ID；移除后刷新原视图。后端运行源码未修改。后端位置接口没有服务端修订CAS，客户端校验不能阻止其他会话并发变化。后端支持某些跨库副本及只读源复制场景，本阶段UI保守限制同库writer。最后位置移除进入回收站，恢复UI尚未新增。
实际测试：npm run test:state，32/32（新增3项），状态TypeScript编译通过，模拟传输；python -B -m unittest -v test_workspace_alpha_r04（system目录），1/1，1.352秒，真实FastAPI/SQLite验证共享身份、多位置、独立副本正文隔离、移动、移除与回收站。合计33/33，退出码0。累计495项测试资产（453 Python+42 Node），其余462项未重跑。完整React/TSX构建、真实浏览器未验证；PDF标注、OCR UI、ERT V0.2尚未实现。正式发行BLOCKED。
