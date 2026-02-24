from sqlmodel import create_engine, Session, SQLModel
from .config import settings

engine = create_engine(settings.DATABASE_URL, echo=True)

def init_db():
    # 在这里导入模型，确保它们被 SQLModel 识别
    from app.models.diary import Diary
    from app.models.image import DiaryImage
    
    # create_all 会自动检查表是否存在，不存在才会创建
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session