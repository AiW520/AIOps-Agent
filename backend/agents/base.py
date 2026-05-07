from abc import ABC, abstractmethod
from typing import AsyncGenerator, Dict, Any
from backend.services.deepseek_service import deepseek_service


class BaseAgent(ABC):
    def __init__(self, name: str, role: str):
        self.name = name
        self.role = role

    @abstractmethod
    def build_prompt(self, context: Dict[str, Any]) -> list:
        pass

    async def think(self, context: Dict[str, Any]) -> str:
        messages = self.build_prompt(context)
        return await deepseek_service.chat(messages)

    async def think_stream(self, context: Dict[str, Any]) -> AsyncGenerator[str, None]:
        messages = self.build_prompt(context)
        async for token in deepseek_service.chat_stream(messages):
            yield token
