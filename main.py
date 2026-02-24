import sys
import os
import uvicorn
import webbrowser
from pathlib import Path
from threading import Timer
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager
from dotenv import load_dotenv

# --- 1. 路径核心逻辑 ---
if getattr(sys, 'frozen', False):
    # 打包后的环境
    BASE_DIR = Path(sys._MEIPASS).resolve()       # 存放 HTML/静态文件 (内部)
    ROOT_DIR = Path(sys.executable).parent.resolve() # 存放 .env/数据库/图片 (外部)
else:
    # 开发环境
    BASE_DIR = Path(__file__).parent.resolve()
    ROOT_DIR = BASE_DIR

# --- 2. 强制加载配置并同步 Settings (关键点) ---
env_path = ROOT_DIR / ".env"
load_dotenv(dotenv_path=env_path)

# 导入 settings 并强制覆盖它的路径属性，确保 StorageService 使用正确的物理路径
from app.core.config import settings

settings.BASE_DIR = ROOT_DIR
settings.DATA_DIR = ROOT_DIR / "data"
settings.UPLOAD_DIR = ROOT_DIR / "static" / "uploads"
# 强制覆盖数据库 URL 环境变量
os.environ["DATABASE_URL"] = f"sqlite:///{settings.DATA_DIR}/spring_feast.db"
settings.DATABASE_URL = os.environ["DATABASE_URL"]

# --- 3. 导入业务模块 (必须在 settings 同步后导入) ---
from app.core.database import init_db
from app.api import diary, ai

# 定义路径
STATIC_DIR = BASE_DIR / "static"
UPLOAD_DIR = settings.UPLOAD_DIR  # 使用 settings 统一后的路径
DATA_DIR = settings.DATA_DIR

# 自动创建持久化文件夹
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
DATA_DIR.mkdir(parents=True, exist_ok=True)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 初始化数据库
    init_db()
    yield

app = FastAPI(title="梦海拾遗", lifespan=lifespan)

# --- 4. 挂载静态文件 ---
# 注意顺序：必须先挂载具体的子路径 uploads (外部物理路径)
app.mount("/static/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")
# 再挂载通用的 static 路径 (打包内部的 HTML/CSS/JS)
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

# 挂载 API
app.include_router(diary.router)
app.include_router(ai.router)

# --- 5. 页面路由中心 ---
@app.get("/")
async def page_index():
    return FileResponse(str(STATIC_DIR / "index.html"))

@app.get("/writing")
async def page_writing():
    return FileResponse(str(STATIC_DIR / "writing.html"))

@app.get("/gallery")
async def page_gallery():
    return FileResponse(str(STATIC_DIR / "gallery.html"))

@app.get("/summary")
async def page_summary():
    return FileResponse(str(STATIC_DIR / "summary.html"))

# --- 6. 启动逻辑 ---
def open_browser():
    webbrowser.open("http://127.0.0.1:8000")

if __name__ == "__main__":
    # 修复 --noconsole 下的输出流问题 (如果后续打包用 console=False)
    if sys.stdout is None:
        sys.stdout = open(os.devnull, "w")
    if sys.stderr is None:
        sys.stderr = open(os.devnull, "w")

    print(f"运行模式: {'打包模式' if getattr(sys, 'frozen', False) else '开发模式'}")
    print(f"资源位置: {STATIC_DIR}")
    print(f"存储位置: {UPLOAD_DIR}")
    
    Timer(1.5, open_browser).start()
    uvicorn.run(app, host="127.0.0.1", port=8000)