import os
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from sqlmodel import Session, select, or_
from sqlalchemy.orm import selectinload
from datetime import datetime

from app.core.database import get_session
from app.models.diary import Diary
from app.models.image import DiaryImage
from app.services.ai_service import AIService
from app.services.storage import StorageService
from app.core.config import settings

router = APIRouter(prefix="/diaries", tags=["日记管理"])
ai_service = AIService()

# 1. 保存记忆
@router.post("/")
async def create_diary(content: str, title: str = None, session: Session = Depends(get_session)):
    try:
        # 【核心修正】：将 analyze 修改为 get_essence
        essence = await ai_service.get_essence(content)
    except Exception as e:
        # 【调试建议】：打印出错误原因，方便你在终端看到是 API Key 错了还是网络断了
        print(f"AI 分析失败: {e}")
        essence = {"score": 0.0, "label": "中性", "summary": title or "无题"}

    new_diary = Diary(
        content=content,
        title=essence.get("summary") or title or "无题",
        mood_score=essence.get("score", 0.0),
        mood_label=essence.get("label", "中性"),
        month_index=datetime.now().strftime("%Y-%m")
    )
    session.add(new_diary)
    session.commit()
    session.refresh(new_diary)
    return new_diary

# 2. 上传图像碎片
@router.post("/{diary_id}/images")
async def upload_image(diary_id: int, file: UploadFile = File(...), session: Session = Depends(get_session)):
    path = await StorageService.save_image(file)
    new_img = DiaryImage(file_path=path, diary_id=diary_id)
    session.add(new_img)
    session.commit()
    return {"path": path}

# 3. 按月索引
@router.get("/month/{month}")
async def get_by_month(month: str, session: Session = Depends(get_session)):
    statement = (
        select(Diary)
        .where(Diary.month_index == month)
        .options(selectinload(Diary.images))
        .order_by(Diary.created_at.desc())
    )
    results = session.exec(statement).all()
    
    output = []
    for d in results:
        d_dict = d.model_dump()
        d_dict["images"] = [img.model_dump() for img in d.images]
        output.append(d_dict)
    return output

# 4. 关键词检索
@router.get("/search")
async def search_diaries(q: str = Query(...), session: Session = Depends(get_session)):
    statement = (
        select(Diary)
        .where(or_(Diary.content.contains(q), Diary.title.contains(q)))
        .options(selectinload(Diary.images))
        .order_by(Diary.created_at.desc())
    )
    results = session.exec(statement).all()
    output = []
    for d in results:
        d_dict = d.model_dump()
        d_dict["images"] = [img.model_dump() for img in d.images]
        output.append(d_dict)
    return output

# 5. 删除记忆
@router.delete("/{diary_id}")
async def delete_diary(diary_id: int, session: Session = Depends(get_session)):
    statement = select(Diary).where(Diary.id == diary_id).options(selectinload(Diary.images))
    diary = session.exec(statement).first()
    if not diary:
        raise HTTPException(status_code=404, detail="记忆不存在")
    
    # 删除关联的物理图片文件
    for img in diary.images:
        # 修正路径逻辑：从 settings 获取最新的 UPLOAD_DIR 基础路径
        # img.file_path 存储的是 "static/uploads/xxx.png"
        # 我们需要提取出文件名
        filename = os.path.basename(img.file_path)
        full_path = settings.UPLOAD_DIR / filename
        
        try:
            if full_path.exists():
                os.remove(full_path)
        except Exception as e:
            print(f"删除图片文件失败: {e}")

    session.delete(diary)
    session.commit()
    return {"status": "success"}