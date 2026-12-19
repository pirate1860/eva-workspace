# RES-002 汉化资源研究报告 V0.1
日期：2026-12-14。状态：部分完成，完整资源扫描受阻。

## 结果
核查 README、术语表、build.py 及官方产品页面。README 声明支持 4.4，计 5,928 条界面文字；未独立统计。脚本有 27 个模块配置入口，不等于 27 个实际翻译目录或功能子系统。自主整理 108 条候选需求，包含官方 4.5 增量。候选清单不是完整原子功能全集。

## 资源机制
资源按模块和表组织；译文键为程序内部键，值为译文。英文原表需从合法安装的 macOS 应用提取。构建脚本检查占位符一致性并以英文回退；语言或国家列表部分排除。研究不执行安装或构建脚本，不分发译文。README 限于个人学习使用，未确认通用开源授权。

## 阻塞与缺口
translations 目录及 GitHub tree API 未能通过当前网页访问工具读取；未获取固定 commit SHA，未下载全部 JSON，未运行原版软件。当前不能确认表数量、实际条目数、重复键或逐键功能覆盖率。官方已公布 4.5，故建议 4.4 资源基线与 4.5 差异基线分开。所有行为尚未真机对照。

## 对 EVA 的影响
应增加或细化文档印记、扫描设备、网站输出、通讯录、报告、表单、系统分享、WebDAV 与平台专属替代项。保留 28 个顶层子系统，先建立映射，不急于调整物理模块边界。
首要数据模型风险仍是对象身份与位置、版本、删除恢复以及跨库引用语义。

## 下一步
RES-001 官方功能资料系统索引；RES-002B 获得可访问的合法资源快照后执行只读扫描；RES-DOC-001 用合成样本验证核心对象行为。候选矩阵须经证据补全后合并正式矩阵，不覆盖此前已有 ID。

## 证据入口
- S1 [仓库 README](https://github.com/xbxpower/devonthink4-zh)：仓库声明、结构与授权提示
- S2 [术语表](https://github.com/xbxpower/devonthink4-zh/blob/main/GLOSSARY.md)：功能术语线索
- S3 [构建脚本](https://github.com/xbxpower/devonthink4-zh/blob/main/build.py)：模块入口及资源格式
- S4 [官方版本对照](https://shop.devontechnologies.com/apps/devonthink/editions)：版本功能范围
- S5 [官方第四代介绍](https://www.devontechnologies.com/apps/devonthink/new)：第四代新增功能
- S6 [官方发布说明](https://www.devontechnologies.com/apps/devonthink/releases/)：4.5 版本增量
- S7 [官方文档处理介绍](https://shop.devontechnologies.com/apps/devonthink/office)：文档处理能力
