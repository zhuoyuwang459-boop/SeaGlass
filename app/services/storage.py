import shutil
import uuid
from pathlib import Path
from fastapi import UploadFile
from app.core.config import settings

class StorageService:
    @staticmethod
    async def save_image(file: UploadFile) -> str:
        suffix = Path(file.filename).suffix
        filename = f"{uuid.uuid4().hex}{suffix}"
        full_path = settings.UPLOAD_DIR / filename
        
        with open(full_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        return f"static/uploads/{filename}"