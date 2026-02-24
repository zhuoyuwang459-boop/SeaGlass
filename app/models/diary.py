# app/models/diary.py
from datetime import datetime
from typing import Optional, List, TYPE_CHECKING
from sqlmodel import Field, SQLModel, Relationship

if TYPE_CHECKING:
    from .image import DiaryImage

class Diary(SQLModel, table=True):
    __table_args__ = {"extend_existing": True}

    id: Optional[int] = Field(default=None, primary_key=True)
    title: Optional[str] = None
    content: str
    created_at: datetime = Field(default_factory=datetime.now)
    month_index: str = Field(index=True)
    mood_score: float = 0.0
    mood_label: str = "平静"
    
    # 修改这里：我们需要确保 Relationship 能够被 Pydantic 识别并序列化
    images: List["DiaryImage"] = Relationship(
        back_populates="diary",
        sa_relationship_kwargs={"lazy": "selectin"}
    )