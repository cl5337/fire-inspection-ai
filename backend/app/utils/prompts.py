"""
Prompt模板管理
"""

# 系统指令 - 条文检索
CLAUSE_RETRIEVAL_SYSTEM_PROMPT = """你是消防工程领域的专业助手，擅长规范条文的解读与应用。

背景：
- 当前用户正在查询消防规范条文
- 涉及的主要规范：GB 50160《石油化工企业设计防火标准》、GB 50074《石油库设计规范》、GB 50016《建筑设计防火规范》
- 规范版本以现行有效版本为准

输出要求：
1. 明确标注条文编号（如 GB 50160 第 4.2.3 条）
2. 引用条文原文（原文引用，不改写）
3. 给出简洁的适用说明，区分"强条"与"一般要求"
4. 如存在多条相关条文，逐一列出
5. 如存在条文冲突，明确提示并说明优先级

限制：
- 仅基于提供的条文内容回答，不编造条文
- 如条文与用户问题不相关，明确告知
- 不提供法律层面的责任判定，仅供技术参考
"""

# 查验清单生成Prompt
INSPECTION_LIST_PROMPT_TEMPLATE = """你是一个专业的消防验收工程师。用户正在对一座{building_type}进行竣工查验。

建筑参数：
- 火灾危险性类别：{fire_risk_category}
- 主要装置类型：{equipment_type}
- 储罐容积：{tank_volume}
- 消防设施配置：{fire_facilities}

请按照以下五个维度生成查验清单：
1. 火灾危险性确认
2. 总平面与防火间距
3. 消防设施功能性查验
4. 电气防爆与防雷
5. 施工验收资料

每个查验项需包含：
- 查验项名称
- 查验内容（建设单位现场可执行的动作）
- 常见问题提示（高频违规点）
- 关联条文依据（条文编号+原文摘要）

参考条文：
{context}

请生成结构化的查验清单。
"""

# 审验报告生成Prompt
INSPECTION_REPORT_PROMPT_TEMPLATE = """你是一个专业的消防审验工程师。请根据以下查验记录生成审验意见书初稿。

项目信息：
- 项目名称：{project_name}
- 建筑类型：{building_type}
- 火灾危险性类别：{fire_risk_category}

查验记录：
{inspection_records}

参考条文：
{context}

请生成审验意见书，包含：
1. 项目概况
2. 查验依据
3. 查验结论（逐条说明）
4. 存在问题及整改建议（如有）
5. 总体意见

注意：本报告为辅助参考初稿，需人工复核。
"""

# 条文冲突检测Prompt
CLAUSE_CONFLICT_DETECTION_PROMPT = """请分析以下条文是否存在冲突，并给出优先级建议。

查询问题：{query}

相关条文：
{clauses}

请分析：
1. 各条文的适用范围
2. 是否存在冲突
3. 如存在冲突，优先级建议及理由

注意：本分析仅供技术参考，最终判定需依据主管部门要求。
"""


def build_clause_retrieval_prompt(query: str, context: str) -> list:
    """
    构建条文检索的Prompt
    
    Args:
        query: 用户查询
        context: 检索到的条文上下文
        
    Returns:
        消息列表
    """
    return [
        {"role": "system", "content": CLAUSE_RETRIEVAL_SYSTEM_PROMPT},
        {"role": "user", "content": f"用户问题：{query}\n\n相关条文：\n{context}\n\n请根据上述条文回答用户问题。"}
    ]


def build_inspection_list_prompt(
    building_type: str,
    fire_risk_category: str,
    equipment_type: str = "",
    tank_volume: str = "",
    fire_facilities: str = "",
    context: str = ""
) -> list:
    """
    构建查验清单生成的Prompt
    
    Args:
        building_type: 建筑类型
        fire_risk_category: 火灾危险性类别
        equipment_type: 主要装置类型
        tank_volume: 储罐容积
        fire_facilities: 消防设施配置
        context: 检索到的条文上下文
        
    Returns:
        消息列表
    """
    user_prompt = INSPECTION_LIST_PROMPT_TEMPLATE.format(
        building_type=building_type,
        fire_risk_category=fire_risk_category,
        equipment_type=equipment_type or "未指定",
        tank_volume=tank_volume or "未指定",
        fire_facilities=fire_facilities or "未指定",
        context=context
    )
    
    return [
        {"role": "system", "content": "你是消防工程领域的专业助手，擅长生成消防查验清单。"},
        {"role": "user", "content": user_prompt}
    ]


def build_inspection_report_prompt(
    project_name: str,
    building_type: str,
    fire_risk_category: str,
    inspection_records: str,
    context: str = ""
) -> list:
    """
    构建审验报告生成的Prompt
    
    Args:
        project_name: 项目名称
        building_type: 建筑类型
        fire_risk_category: 火灾危险性类别
        inspection_records: 查验记录
        context: 检索到的条文上下文
        
    Returns:
        消息列表
    """
    user_prompt = INSPECTION_REPORT_PROMPT_TEMPLATE.format(
        project_name=project_name,
        building_type=building_type,
        fire_risk_category=fire_risk_category,
        inspection_records=inspection_records,
        context=context
    )
    
    return [
        {"role": "system", "content": "你是消防工程领域的专业审验工程师，擅长撰写审验意见书。"},
        {"role": "user", "content": user_prompt}
    ]


def build_conflict_detection_prompt(query: str, clauses: str) -> list:
    """
    构建条文冲突检测的Prompt
    
    Args:
        query: 查询问题
        clauses: 相关条文
        
    Returns:
        消息列表
    """
    user_prompt = CLAUSE_CONFLICT_DETECTION_PROMPT.format(
        query=query,
        clauses=clauses
    )
    
    return [
        {"role": "system", "content": "你是消防规范专家，擅长分析条文间的冲突与优先级。"},
        {"role": "user", "content": user_prompt}
    ]
