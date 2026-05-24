"""
大语言模型服务
"""
from openai import AsyncOpenAI
from typing import List, Dict, Optional, AsyncGenerator
import httpx
from app.core.config import settings


class LLMService:
    """大语言模型服务"""
    
    def __init__(self):
        self.clients = {}
        self._init_clients()
    
    def _init_clients(self):
        """初始化各模型客户端"""
        # 通义千问
        if settings.QWEN_API_KEY:
            self.clients["qwen"] = AsyncOpenAI(
                api_key=settings.QWEN_API_KEY,
                base_url=settings.QWEN_BASE_URL
            )
        
        # KIMI
        if settings.KIMI_API_KEY:
            self.clients["kimi"] = AsyncOpenAI(
                api_key=settings.KIMI_API_KEY,
                base_url="https://api.moonshot.cn/v1"
            )
    
    async def chat_completion(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        temperature: float = 0.3,
        max_tokens: int = 2000,
        stream: bool = False
    ) -> str:
        """
        对话补全
        
        Args:
            messages: 消息列表
            model: 模型名称
            temperature: 温度参数
            max_tokens: 最大token数
            stream: 是否流式输出
            
        Returns:
            生成的文本
        """
        if not model:
            model = settings.DEFAULT_LLM_MODEL
        
        # 确定使用哪个客户端
        if "qwen" in model.lower():
            client = self.clients.get("qwen")
            model_name = model if model else "qwen-max"
        elif "moonshot" in model.lower() or "kimi" in model.lower():
            client = self.clients.get("kimi")
            model_name = model if model else "moonshot-v1-8k"
        else:
            # 默认使用通义千问
            client = self.clients.get("qwen")
            model_name = model
        
        if not client:
            raise ValueError(f"No client available for model: {model}")
        
        try:
            response = await client.chat.completions.create(
                model=model_name,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=stream
            )
            
            if stream:
                return response  # 返回流式响应对象
            else:
                return response.choices[0].message.content
                
        except Exception as e:
            print(f"Error in chat completion: {e}")
            raise
    
    async def chat_completion_stream(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        temperature: float = 0.3,
        max_tokens: int = 2000
    ) -> AsyncGenerator[str, None]:
        """
        流式对话补全
        
        Args:
            messages: 消息列表
            model: 模型名称
            temperature: 温度参数
            max_tokens: 最大token数
            
        Yields:
            生成的文本片段
        """
        if not model:
            model = settings.DEFAULT_LLM_MODEL
        
        # 确定使用哪个客户端
        if "qwen" in model.lower():
            client = self.clients.get("qwen")
            model_name = model if model else "qwen-max"
        elif "moonshot" in model.lower() or "kimi" in model.lower():
            client = self.clients.get("kimi")
            model_name = model if model else "moonshot-v1-8k"
        else:
            client = self.clients.get("qwen")
            model_name = model
        
        if not client:
            raise ValueError(f"No client available for model: {model}")
        
        try:
            response = await client.chat.completions.create(
                model=model_name,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=True
            )
            
            async for chunk in response:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
                    
        except Exception as e:
            print(f"Error in stream completion: {e}")
            raise


# 全局LLM服务实例
llm_service = LLMService()
