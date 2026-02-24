# app/core/config.py
import os
import sys
from pathlib import Path
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

# --- 核心修改：自动识别环境 ---
if getattr(sys, 'frozen', False):
    # 如果是打包后的环境，ROOT_DIR 是 EXE 所在目录
    ROOT_DIR = Path(sys.executable).parent.resolve()
else:
    # 如果是开发环境，ROOT_DIR 是项目根目录
    ROOT_DIR = Path(__file__).resolve().parent.parent.parent

# 加载 .env
load_dotenv(ROOT_DIR / ".env")

class Settings(BaseSettings):
    PROJECT_NAME: str = "春日宴"
    AI_API_KEY: str = os.getenv("AI_API_KEY", "")
    AI_BASE_URL: str = os.getenv("AI_BASE_URL", "https://api.deepseek.com")
    
    BASE_DIR: Path = ROOT_DIR 
    DATA_DIR: Path = ROOT_DIR / "data"
    UPLOAD_DIR: Path = ROOT_DIR / "static" / "uploads"
    DATABASE_URL: str = f"sqlite:///{ROOT_DIR}/data/spring_feast.db"

settings = Settings()

# 注意：不要在配置文件里直接 mkdir，
# 建议把创建文件夹的逻辑放在程序启动时（main.py）