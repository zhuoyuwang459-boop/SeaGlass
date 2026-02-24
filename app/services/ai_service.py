import openai
import json
from app.core.config import settings
from app.core.prompts import DiaryPrompts

class AIService:
    def __init__(self):
        self.client = openai.AsyncOpenAI(
            api_key=settings.AI_API_KEY, 
            base_url=settings.AI_BASE_URL
        )

    async def get_echo_stream(self, content: str):
        """流式回响：返回生成器"""
        response = await self.client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": DiaryPrompts.ECHO_SYSTEM},
                {"role": "user", "content": content}
            ],
            stream=True
        )
        async for chunk in response:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content

    async def get_essence(self, content: str):
        """结构化分析：返回 JSON 对象"""
        response = await self.client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": DiaryPrompts.ESSENCE_SYSTEM},
                {"role": "user", "content": content}
            ],
            response_format={'type': 'json_object'}
        )
        return json.loads(response.choices[0].message.content)

    async def get_summary_report(self, content: str):
        """灵魂报告：返回长文本"""
        response = await self.client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": DiaryPrompts.SUMMARY_SYSTEM},
                {"role": "user", "content": f"这是我最近的记忆碎片：\n{content}"}
            ]
        )
        return response.choices[0].message.content