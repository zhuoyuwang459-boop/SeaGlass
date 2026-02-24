from typing import Optional, TYPE_CHECKING
from sqlmodel import Field, SQLModel, Relationship

if TYPE_CHECKING:
    from .diary import Diary

class DiaryImage(SQLModel, table=True):
    __table_args__ = {"extend_existing": True}
    
    id: Optional[int] = Field(default=None, primary_key=True)
    file_path: str
    ai_caption: Optional[str] = None
    
    diary_id: Optional[int] = Field(default=None, foreign_key="diary.id")
    diary: Optional["Diary"] = Relationship(back_populates="images")