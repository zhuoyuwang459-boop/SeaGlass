from fastapi import APIRouter, Body
from fastapi.responses import StreamingResponse
from app.services.ai_service import AIService

router = APIRouter(prefix="/ai", tags=["AI 互动"])
ai_service = AIService()

@router.post("/echo")
async def echo_interaction(content: str = Body(..., embed=True)):
    """对应：潜心录的实时流式反馈"""
    return StreamingResponse(
        ai_service.get_echo_stream(content), 
        media_type="text/event-stream"
    )

@router.post("/summary")
async def soul_summary(content: str = Body(..., embed=True)):
    """对应：潮汐简的深度灵魂报告"""
    report = await ai_service.get_summary_report(content)
    return {"report": report}

# 注意：essence 接口通常在 diary.py 保存日记时在内部调用
# 这里的逻辑已经完全移入 ai_service.get_essence 中