"""
WiseNet (CollectiveRAG) - 外部大模型API服务集成
支持OpenAI、Anthropic、Google Gemini等服务商
"""

import httpx
import asyncio
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum


class APIProvider(Enum):
    """支持的API服务商"""

    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GOOGLE = "google"
    DEEPSEEK = "deepseek"
    ZHIPU = "zhipu"


@dataclass
class APIResponse:
    """API响应数据结构"""

    content: str
    provider: str
    model: str
    success: bool
    error: Optional[str] = None
    usage: Optional[Dict[str, Any]] = None


class ExternalAPIClient:
    """外部大模型API客户端"""

    def __init__(self, api_key_manager):
        self.api_key_manager = api_key_manager
        self.clients = {}

        # API配置
        self.api_configs = {
            APIProvider.OPENAI: {
                "base_url": "https://api.openai.com/v1",
                "models": ["gpt-4", "gpt-4-turbo", "gpt-3.5-turbo"],
                "headers": lambda key: {"Authorization": f"Bearer {key}"},
            },
            APIProvider.ANTHROPIC: {
                "base_url": "https://api.anthropic.com/v1",
                "models": ["claude-3-opus", "claude-3-sonnet", "claude-3-haiku"],
                "headers": lambda key: {
                    "x-api-key": key,
                    "anthropic-version": "2023-06-01",
                },
            },
            APIProvider.GOOGLE: {
                "base_url": "https://generativelanguage.googleapis.com/v1beta",
                "models": ["gemini-pro", "gemini-pro-vision"],
                "headers": lambda key: {"X-API-Key": key},
            },
            APIProvider.DEEPSEEK: {
                "base_url": "https://api.deepseek.com/v1",
                "models": ["deepseek-chat", "deepseek-coder"],
                "headers": lambda key: {"Authorization": f"Bearer {key}"},
            },
            APIProvider.ZHIPU: {
                "base_url": "https://open.bigmodel.cn/api/paas/v4",
                "models": ["glm-4", "glm-4v", "glm-3-turbo"],
                "headers": lambda key: {"Authorization": f"Bearer {key}"},
            },
        }

    async def _make_openai_request(
        self, provider: APIProvider, model: str, messages: List[Dict], api_key: str
    ) -> APIResponse:
        """OpenAI格式API请求"""
        try:
            config = self.api_configs[provider]
            headers = {"Content-Type": "application/json", **config["headers"](api_key)}

            payload = {
                "model": model,
                "messages": messages,
                "max_tokens": 2000,
                "temperature": 0.7,
            }

            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{config['base_url']}/chat/completions",
                    headers=headers,
                    json=payload,
                )

                if response.status_code == 200:
                    data = response.json()
                    content = data["choices"][0]["message"]["content"]
                    return APIResponse(
                        content=content,
                        provider=provider.value,
                        model=model,
                        success=True,
                        usage=data.get("usage"),
                    )
                else:
                    return APIResponse(
                        content="",
                        provider=provider.value,
                        model=model,
                        success=False,
                        error=f"API错误: {response.status_code} - {response.text}",
                    )

        except Exception as e:
            return APIResponse(
                content="",
                provider=provider.value,
                model=model,
                success=False,
                error=f"请求失败: {str(e)}",
            )

    async def _make_anthropic_request(
        self, model: str, messages: List[Dict], api_key: str
    ) -> APIResponse:
        """Anthropic Claude API请求"""
        try:
            config = self.api_configs[APIProvider.ANTHROPIC]
            headers = {"Content-Type": "application/json", **config["headers"](api_key)}

            # 转换消息格式
            system_message = ""
            user_messages = []

            for msg in messages:
                if msg["role"] == "system":
                    system_message = msg["content"]
                else:
                    user_messages.append(msg)

            payload = {"model": model, "max_tokens": 2000, "messages": user_messages}

            if system_message:
                payload["system"] = system_message

            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{config['base_url']}/messages", headers=headers, json=payload
                )

                if response.status_code == 200:
                    data = response.json()
                    content = data["content"][0]["text"]
                    return APIResponse(
                        content=content,
                        provider="anthropic",
                        model=model,
                        success=True,
                        usage=data.get("usage"),
                    )
                else:
                    return APIResponse(
                        content="",
                        provider="anthropic",
                        model=model,
                        success=False,
                        error=f"API错误: {response.status_code} - {response.text}",
                    )

        except Exception as e:
            return APIResponse(
                content="",
                provider="anthropic",
                model=model,
                success=False,
                error=f"请求失败: {str(e)}",
            )

    async def _make_google_request(
        self, model: str, messages: List[Dict], api_key: str
    ) -> APIResponse:
        """Google Gemini API请求"""
        try:
            config = self.api_configs[APIProvider.GOOGLE]

            # 转换消息格式
            prompt = ""
            for msg in messages:
                role = "User" if msg["role"] == "user" else "Model"
                prompt += f"{role}: {msg['content']}\n"
            prompt += "Model:"

            payload = {
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"maxOutputTokens": 2000, "temperature": 0.7},
            }

            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{config['base_url']}/models/{model}:generateContent?key={api_key}",
                    headers={"Content-Type": "application/json"},
                    json=payload,
                )

                if response.status_code == 200:
                    data = response.json()
                    content = data["candidates"][0]["content"]["parts"][0]["text"]
                    return APIResponse(
                        content=content,
                        provider="google",
                        model=model,
                        success=True,
                        usage=data.get("usageMetadata"),
                    )
                else:
                    return APIResponse(
                        content="",
                        provider="google",
                        model=model,
                        success=False,
                        error=f"API错误: {response.status_code} - {response.text}",
                    )

        except Exception as e:
            return APIResponse(
                content="",
                provider="google",
                model=model,
                success=False,
                error=f"请求失败: {str(e)}",
            )

    async def query_external_api(
        self, provider: str, model: str, query: str
    ) -> APIResponse:
        """查询外部API"""
        try:
            provider_enum = APIProvider(provider)
            api_key = self.api_key_manager.get_api_key(provider)

            if not api_key:
                return APIResponse(
                    content="",
                    provider=provider,
                    model=model,
                    success=False,
                    error=f"未配置{provider}的API密钥",
                )

            # 构建消息格式
            messages = [{"role": "user", "content": query}]

            # 根据服务商调用相应的API
            if provider_enum == APIProvider.ANTHROPIC:
                return await self._make_anthropic_request(model, messages, api_key)
            elif provider_enum == APIProvider.GOOGLE:
                return await self._make_google_request(model, messages, api_key)
            else:
                # OpenAI格式 (包括OpenAI, DeepSeek, 智谱等)
                return await self._make_openai_request(
                    provider_enum, model, messages, api_key
                )

        except ValueError:
            return APIResponse(
                content="",
                provider=provider,
                model=model,
                success=False,
                error=f"不支持的服务商: {provider}",
            )

    def get_available_models(self, provider: str) -> List[str]:
        """获取服务商可用模型列表"""
        try:
            provider_enum = APIProvider(provider)
            return self.api_configs[provider_enum]["models"]
        except ValueError:
            return []

    def get_configured_providers(self) -> List[str]:
        """获取已配置API密钥的服务商"""
        return self.api_key_manager.list_providers()

    async def test_api_connection(self, provider: str, model: str) -> bool:
        """测试API连接"""
        test_query = "Hello, this is a connection test."
        response = await self.query_external_api(provider, model, test_query)
        return response.success
