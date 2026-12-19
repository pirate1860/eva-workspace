# SPEC-DOC-001 核心对象模型草案
状态：EVA 候选设计，原版 4.5 未实测。
Document 为稳定逻辑身份；Placement 为库内位置；Version 为内容历史；Blob 为不可变字节；ExternalSource 为外部文件引用（此轮仅设计，不实施）。
Replicate 共用身份，Duplicate 产生独立身份但初始内容可共享。库内复用；禁止跨库 Replicate 作为保守候选。删除单个位置不影响其他位置；最后位置删除进入回收状态；恢复明确选择目标位置。内容变化生成新版本，历史不可变；写入需要预期修订号。
历史证据：https://download.devontechnologies.com/download/devonthink/3.8.2/DEVONthink.help/Contents/Resources/pgs/inandout-import.html
旧版说明中外部索引的同库/跨库复制与删除语义不同，不能直接作为4.5事实。EVA 默认外部源非破坏性；涉及真实文件删除必须明确授权和差异记录。
此轮模型不实现分组复用、真实文件外部索引、用户授权、持久化、自动版本策略和物理对象回收。后续需 PG/S3 一致性及并发事务实验。
