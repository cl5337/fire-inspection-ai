"""
API路由定义
"""
from fastapi import APIRouter, HTTPException, Query, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from typing import List, Optional, Dict
import time
import json

from app.services.rag_engine import rag_engine
from app.services.llm import llm_service
from app.utils.prompts import (
    build_clause_retrieval_prompt,
    build_inspection_list_prompt,
    build_inspection_report_prompt,
    build_conflict_detection_prompt
)
from app.core.config import settings

router = APIRouter()


# ============ 请求模型 ============

class ClauseSearchRequest(BaseModel):
    """条文检索请求"""
    query: str = Field(..., description="查询内容", min_length=1)
    code_id: Optional[str] = Field(None, description="规范编号过滤，如 GB50160")
    top_k: int = Field(5, description="返回结果数量", ge=1, le=20)


class InspectionListRequest(BaseModel):
    """查验清单生成请求"""
    building_type: str = Field(..., description="建筑类型，如：石油化工工厂")
    fire_risk_category: str = Field(..., description="火灾危险性类别，如：甲类")
    equipment_type: Optional[str] = Field(None, description="主要装置类型")
    tank_volume: Optional[str] = Field(None, description="储罐容积")
    fire_facilities: Optional[str] = Field(None, description="消防设施配置")


class InspectionReportRequest(BaseModel):
    """审验报告生成请求"""
    project_name: str = Field(..., description="项目名称")
    building_type: str = Field(..., description="建筑类型")
    fire_risk_category: str = Field(..., description="火灾危险性类别")
    inspection_records: List[Dict] = Field(..., description="查验记录列表")


class ConflictDetectionRequest(BaseModel):
    """条文冲突检测请求"""
    query: str = Field(..., description="查询问题")
    clause_ids: Optional[List[str]] = Field(None, description="指定条文ID列表")


# ============ 响应模型 ============

class ClauseSearchResult(BaseModel):
    """条文检索结果项"""
    clause_id: str
    code_id: str
    code_name: str
    clause_no: str
    clause_title: str
    clause_text: str
    clause_type: Optional[str]
    score: float


class ClauseSearchResponse(BaseModel):
    """条文检索响应"""
    query: str
    results: List[ClauseSearchResult]
    answer: str
    response_time_ms: int


class InspectionListResponse(BaseModel):
    """查验清单响应"""
    building_type: str
    fire_risk_category: str
    checklist: str
    response_time_ms: int


class InspectionReportResponse(BaseModel):
    """审验报告响应"""
    project_name: str
    report_content: str
    disclaimer: str
    response_time_ms: int


# ============ API端点 ============

@router.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "app_name": settings.APP_NAME,
        "version": settings.APP_VERSION
    }


@router.post("/clauses/search", response_model=ClauseSearchResponse)
async def search_clauses(request: ClauseSearchRequest):
    """
    条文语义检索
    
    根据用户查询检索相关消防规范条文
    """
    start_time = time.time()
    
    try:
        # 1. 构建过滤条件
        filter_conditions = {}
        if request.code_id:
            filter_conditions["code_id"] = request.code_id
        
        # 2. RAG检索
        retrieval_results = await rag_engine.retrieve(
            query=request.query,
            filter_conditions=filter_conditions if filter_conditions else None
        )
        
        # 3. 格式化检索结果
        formatted_results = []
        for result in retrieval_results:
            payload = result.get("payload", {})
            formatted_results.append(ClauseSearchResult(
                clause_id=payload.get("clause_id", ""),
                code_id=payload.get("code_id", ""),
                code_name=payload.get("code_name", ""),
                clause_no=payload.get("clause_no", ""),
                clause_title=payload.get("clause_title", ""),
                clause_text=payload.get("clause_text", ""),
                clause_type=payload.get("clause_type"),
                score=result.get("score", 0)
            ))
        
        # 4. 构建上下文并调用LLM生成答案
        context = rag_engine.format_context(retrieval_results)
        messages = build_clause_retrieval_prompt(request.query, context)
        
        answer = await llm_service.chat_completion(
            messages=messages,
            temperature=0.3,
            max_tokens=2000
        )
        
        response_time_ms = int((time.time() - start_time) * 1000)
        
        return ClauseSearchResponse(
            query=request.query,
            results=formatted_results,
            answer=answer,
            response_time_ms=response_time_ms
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"检索失败: {str(e)}")


@router.post("/inspection/list", response_model=InspectionListResponse)
async def generate_inspection_list(request: InspectionListRequest):
    """
    场景化查验清单生成
    
    根据建筑类型和参数生成查验清单
    """
    start_time = time.time()
    
    try:
        # 1. 检索相关条文
        query = f"{request.building_type} {request.fire_risk_category} 消防查验"
        retrieval_results = await rag_engine.retrieve(query=query)
        context = rag_engine.format_context(retrieval_results)
        
        # 2. 构建Prompt并调用LLM
        messages = build_inspection_list_prompt(
            building_type=request.building_type,
            fire_risk_category=request.fire_risk_category,
            equipment_type=request.equipment_type,
            tank_volume=request.tank_volume,
            fire_facilities=request.fire_facilities,
            context=context
        )
        
        checklist = await llm_service.chat_completion(
            messages=messages,
            temperature=0.3,
            max_tokens=3000
        )
        
        response_time_ms = int((time.time() - start_time) * 1000)
        
        return InspectionListResponse(
            building_type=request.building_type,
            fire_risk_category=request.fire_risk_category,
            checklist=checklist,
            response_time_ms=response_time_ms
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"生成清单失败: {str(e)}")


@router.post("/inspection/report", response_model=InspectionReportResponse)
async def generate_inspection_report(request: InspectionReportRequest):
    """
    审验报告辅助生成
    
    根据查验记录生成审验意见书初稿
    """
    start_time = time.time()
    
    try:
        # 1. 格式化查验记录
        records_text = json.dumps(request.inspection_records, ensure_ascii=False, indent=2)
        
        # 2. 检索相关条文
        query = f"{request.building_type} {request.fire_risk_category} 审验"
        retrieval_results = await rag_engine.retrieve(query=query)
        context = rag_engine.format_context(retrieval_results)
        
        # 3. 构建Prompt并调用LLM
        messages = build_inspection_report_prompt(
            project_name=request.project_name,
            building_type=request.building_type,
            fire_risk_category=request.fire_risk_category,
            inspection_records=records_text,
            context=context
        )
        
        report_content = await llm_service.chat_completion(
            messages=messages,
            temperature=0.3,
            max_tokens=3000
        )
        
        response_time_ms = int((time.time() - start_time) * 1000)
        
        return InspectionReportResponse(
            project_name=request.project_name,
            report_content=report_content,
            disclaimer="本报告为辅助参考初稿，需人工复核，不替代专业审验人员的最终判断。",
            response_time_ms=response_time_ms
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"生成报告失败: {str(e)}")


@router.post("/clauses/conflict-detection")
async def detect_clause_conflicts(request: ConflictDetectionRequest):
    """
    条文冲突检测
    
    检测相关条文是否存在冲突并给出优先级建议
    """
    start_time = time.time()
    
    try:
        # 1. 检索相关条文
        retrieval_results = await rag_engine.retrieve(query=request.query)
        
        # 2. 格式化条文
        clauses_text = rag_engine.format_context(retrieval_results)
        
        # 3. 构建Prompt并调用LLM
        messages = build_conflict_detection_prompt(request.query, clauses_text)
        
        analysis = await llm_service.chat_completion(
            messages=messages,
            temperature=0.3,
            max_tokens=2000
        )
        
        response_time_ms = int((time.time() - start_time) * 1000)
        
        return {
            "query": request.query,
            "analysis": analysis,
            "disclaimer": "本分析仅供技术参考，最终判定需依据主管部门要求。",
            "response_time_ms": response_time_ms
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"冲突检测失败: {str(e)}")


@router.post("/clauses/search/stream")
async def search_clauses_stream(request: ClauseSearchRequest):
    """
    条文语义检索（流式输出）
    
    以流式方式返回生成的答案
    """
    async def generate():
        try:
            # 1. RAG检索
            filter_conditions = {}
            if request.code_id:
                filter_conditions["code_id"] = request.code_id
            
            retrieval_results = await rag_engine.retrieve(
                query=request.query,
                filter_conditions=filter_conditions if filter_conditions else None
            )
            
            # 2. 构建上下文并调用LLM流式生成
            context = rag_engine.format_context(retrieval_results)
            messages = build_clause_retrieval_prompt(request.query, context)
            
            async for chunk in llm_service.chat_completion_stream(
                messages=messages,
                temperature=0.3,
                max_tokens=2000
            ):
                yield f"data: {json.dumps({'content': chunk}, ensure_ascii=False)}\n\n"
            
            yield f"data: {json.dumps({'done': True}, ensure_ascii=False)}\n\n"
            
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)}, ensure_ascii=False)}\n\n"
    
    return StreamingResponse(
        generate(),
        media_type="text/event-stream"
    )
