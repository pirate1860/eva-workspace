# Workspace Alpha R05

新增PDF标注、OCR任务及回收站恢复；38项专项通过，累计501项测试资产。完整React构建与浏览器验收未完成，正式发行BLOCKED。详见 docs/WORKSPACE_ALPHA_R05.md。

# Workspace Alpha R04

新增移动、引用、副本、移除位置；33项专项通过，累计495项测试资产。完整React构建及浏览器验收未完成，正式发行BLOCKED。详见 docs/WORKSPACE_ALPHA_R04.md。

# Workspace Alpha R03

PDF阅读、正文预览、See Also/Classify接入源码；34项专项通过，累计491项测试资产。完整React构建和真实浏览器未验收。正式发行BLOCKED。详见 docs/WORKSPACE_ALPHA_R03.md。

# Workspace Alpha R02

新增单文件导入、个人收藏、属性编辑；23项专项通过，累计484项测试资产。完整React构建及真实浏览器未验收，正式发行BLOCKED。详见 docs/WORKSPACE_ALPHA_R02.md。

# Workspace Alpha R01

基于 V0.9.10.7 Unified；新建分组及标签编辑源码、18项专项通过，完整React构建和浏览器未验证。详见 docs/WORKSPACE_ALPHA_R01.md。正式发行BLOCKED。

# V0.9.10.7 Unified 安全集成候选

PDF process模式增加Linux libseccomp网络限制；12项专项通过，473项累计测试资产，461项未重跑。非完整安全沙箱，正式发行BLOCKED。详见 docs/TEST_REPORT_V09107.md。

# V0.9.10.6 Unified

启动审批撤销审计增强；8项专项通过，470项累计测试资产，462项未重跑。详见 docs/TEST_REPORT_V09106.md。正式发行BLOCKED。

# 当前状态：V0.9.10.5 Unified 局部收敛候选

旧初始化阶段描述为历史内容。当前请优先阅读 docs/UNIFIED_V09105.md 与 PROJECT_STATE.md。正式发行BLOCKED。

# Project EVA

DEVONthink 4 Server 功能等效的私有化知识管理系统。

当前阶段：Phase 0A — 初始化。尚未开始正式业务实现。

## 入口
- [项目章程](docs/PROJECT_CHARTER.md)
- [总体设计基线](docs/blueprint/EVA_Design_V1.0.md)
- [路线图](ROADMAP.md)
- [AI 开发规范](AGENTS.md)
- [研究指南](research/RESEARCH_GUIDE.md)
- [功能追踪矩阵](specifications/FEATURE_CATALOG.csv)
- [技术验证](experiments/TECH_VALIDATION.md)
- [决策记录](docs/adr/ADR-0001.md)

## 本地初始化
解压后进入 Project-EVA 目录，执行 `git init`、`git add .`、`git commit -m "chore: initialize EVA research project"`。
先检查研究材料的授权和敏感性，不要直接推送至公开仓库。

首个研究对象：Replicate / Duplicate / 删除恢复。Smart Rules 作为研究工具验证的第二个候选。
