# V0.9.9.7 中文OCR与审批查询
自动OCR语言可通过make_app/assemble的auto_ocr_language或server_system CLI的--auto-ocr-language选择eng/chi_sim/eng+chi_sim，默认eng。有效正文source先采用英文合并结果（包括非空原生正文），若不可用或为空，尝试完整非空简体中文及混合语言结果。并非质量择优；既有英文非空时可能遮蔽更优中文结果。真实Tesseract 5.5.0简体中文合成扫描PDF测试实际识别知识管理，规则匹配、审批、标签及完整性通过。测试使用当前Linux系统Noto CJK字体，不打包字体；其他环境需准备等效字体及语言数据。混合语言端到端未验证。
审批来源guard使用SQLite json_extract或PostgreSQL JSONB筛选对应run_id，最多返回2条并拒绝重复来源，旧凭证兼容与范围检查保留。未建表达式索引，数据库仍可能全表扫描，无量化性能基准，PG分支未实测。
新增3项测试（中文真实OCR、重复来源拒绝、语言参数拒绝）。首次中文测试因有效正文固定英文失败，修复后通过。最终71项实际通过（3新增、68历史），累计447资产（426 Python+21 Node），376未重跑。31表、88路径不变。手动审批UI统一、解析安全接入、正式平台验收仍未完成。发行BLOCKED。
