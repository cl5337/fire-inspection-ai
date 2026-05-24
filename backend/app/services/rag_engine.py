"""
RAG检索引擎服务
"""
from typing import List, Dict, Optional
from app.services.embedding import embedding_service
from app.services.vector_store import vector_store
from app.core.config import settings
import re


class RAGEngine:
    """RAG检索引擎"""
    
    def __init__(self):
        self.embedding_service = embedding_service
        self.vector_store = vector_store
    
    async def retrieve(
        self, 
        query: str,
        top_k_semantic: int = None,
        top_k_keyword: int = None,
        filter_conditions: Optional[Dict] = None
    ) -> List[Dict]:
        """
        多路召回检索
        
        Args:
            query: 查询文本
            top_k_semantic: 语义检索数量
            top_k_keyword: 关键词检索数量（预留接口）
            filter_conditions: 过滤条件
            
        Returns:
            检索结果列表
        """
        if top_k_semantic is None:
            top_k_semantic = settings.RAG_TOP_K_SEMANTIC
        if top_k_keyword is None:
            top_k_keyword = settings.RAG_TOP_K_KEYWORD
        
        # 1. 语义向量召回
        query_vector = self.embedding_service.encode_single(query)
        semantic_results = self.vector_store.search(
            query_vector=query_vector,
            top_k=top_k_semantic,
            filter_conditions=filter_conditions
        )
        
        # 2. 关键词召回（通过MySQL全文检索，预留接口）
        # TODO: 实现MySQL全文检索
        keyword_results = []
        
        # 3. 合并结果并去重
        all_results = self._merge_results(semantic_results, keyword_results)
        
        # 4. 重排序
        reranked_results = self._rerank_results(query, all_results)
        
        return reranked_results[:settings.RAG_TOP_K_FINAL]
    
    def _merge_results(
        self, 
        semantic_results: List[Dict], 
        keyword_results: List[Dict]
    ) -> List[Dict]:
        """
        合并多路召回结果并去重
        
        Args:
            semantic_results: 语义检索结果
            keyword_results: 关键词检索结果
            
        Returns:
            合并后的结果列表
        """
        # 使用字典去重，以clause_id为键
        merged = {}
        
        # 添加语义检索结果（权重较高）
        for result in semantic_results:
            clause_id = result.get("payload", {}).get("clause_id")
            if clause_id:
                merged[clause_id] = {
                    **result,
                    "source": "semantic",
                    "combined_score": result.get("score", 0) * 1.0  # 语义检索权重1.0
                }
        
        # 添加关键词检索结果
        for result in keyword_results:
            clause_id = result.get("payload", {}).get("clause_id")
            if clause_id:
                if clause_id in merged:
                    # 已存在，提升分数
                    merged[clause_id]["combined_score"] += result.get("score", 0) * 0.5
                    merged[clause_id]["source"] = "both"
                else:
                    merged[clause_id] = {
                        **result,
                        "source": "keyword",
                        "combined_score": result.get("score", 0) * 0.5  # 关键词检索权重0.5
                    }
        
        # 转换为列表并按分数排序
        results = list(merged.values())
        results.sort(key=lambda x: x["combined_score"], reverse=True)
        
        return results
    
    def _rerank_results(self, query: str, results: List[Dict]) -> List[Dict]:
        """
        重排序结果
        
        Args:
            query: 查询文本
            results: 待排序的结果列表
            
        Returns:
            重排序后的结果列表
        """
        # 简单的重排序策略：基于关键词匹配度调整分数
        query_keywords = set(self._extract_keywords(query))
        
        for result in results:
            payload = result.get("payload", {})
            clause_text = payload.get("clause_text", "")
            clause_title = payload.get("clause_title", "")
            
            # 提取条文关键词
            text_keywords = set(self._extract_keywords(clause_text + " " + clause_title))
            
            # 计算关键词重叠度
            overlap = len(query_keywords & text_keywords)
            keyword_score = overlap / max(len(query_keywords), 1)
            
            # 调整综合分数
            result["combined_score"] = result["combined_score"] * 0.7 + keyword_score * 0.3
            result["keyword_match_score"] = keyword_score
        
        # 重新排序
        results.sort(key=lambda x: x["combined_score"], reverse=True)
        
        return results
    
    def _extract_keywords(self, text: str) -> List[str]:
        """
        提取关键词
        
        Args:
            text: 输入文本
            
        Returns:
            关键词列表
        """
        # 简单的关键词提取：去除停用词和标点，保留长度>=2的词
        # 实际应用中可以使用更复杂的NLP方法
        
        # 消防领域停用词
        stopwords = {
            "的", "了", "在", "是", "和", "与", "或", "等", "及", "对", "为", "有",
            "应", "宜", "可", "不得", "必须", "符合", "规定", "要求", "标准"
        }
        
        # 清洗文本
        text = re.sub(r'[^\u4e00-\u9fa5a-zA-Z0-9]', ' ', text)
        words = text.split()
        
        # 过滤停用词和短词
        keywords = [w for w in words if len(w) >= 2 and w not in stopwords]
        
        return keywords
    
    def format_context(self, results: List[Dict]) -> str:
        """
        将检索结果格式化为上下文
        
        Args:
            results: 检索结果列表
            
        Returns:
            格式化的上下文文本
        """
        context_parts = []
        
        for i, result in enumerate(results, 1):
            payload = result.get("payload", {})
            code_id = payload.get("code_id", "")
            clause_no = payload.get("clause_no", "")
            clause_title = payload.get("clause_title", "")
            clause_text = payload.get("clause_text", "")
            
            context_parts.append(
                f"【条文{i}】\n"
                f"规范编号：{code_id}\n"
                f"条文编号：{clause_no}\n"
                f"条文标题：{clause_title}\n"
                f"条文内容：{clause_text}\n"
            )
        
        return "\n".join(context_parts)


# 全局RAG引擎实例
rag_engine = RAGEngine()
