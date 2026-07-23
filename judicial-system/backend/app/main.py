from pathlib import Path

"""安置帮教智能台账系统 — 主应用"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from starlette.middleware.sessions import SessionMiddleware
from contextlib import asynccontextmanager

from app.core.config import settings
from app.core.database import create_db_and_tables, get_session
from app.core.security import hash_password
from app.models import User, Person, Visit, EditLog, File
from app.api import auth, persons, visits, files, ocr
from app.admin import setup_admin
from sqlmodel import Session, select


def init_default_user():
    """创建默认管理员账号"""
    from app.core.database import engine
    with Session(engine) as session:
        admin = session.exec(select(User).where(User.username == "admin")).first()
        if not admin:
            admin = User(
                username="admin",
                hashed_password=hash_password("admin123"),
                real_name="系统管理员",
                role="director",
            )
            session.add(admin)
            session.commit()
            print("✅ 默认管理员已创建: admin / admin123")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期"""
    create_db_and_tables()
    init_default_user()
    print(f"🚀 {settings.APP_NAME} 启动完成")
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version="0.2.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Session 中间件（SQLAdmin 需要）
app.add_middleware(SessionMiddleware, secret_key="admin-session-secret")

# 注册路由
app.include_router(auth.router)
app.include_router(persons.router)
app.include_router(visits.router)
app.include_router(files.router)
app.include_router(ocr.router)

# SQLAdmin 管理后台
admin = setup_admin(app)


# 前端 HTML 路径
FRONTEND_DIR = Path(__file__).parent.parent.parent / "frontend"
SCREENSHOTS_DIR = Path(__file__).parent.parent.parent.parent / "screenshots"


@app.get("/")
def root():
    """返回前端页面（如果存在），否则返回 API 信息"""
    index_html = FRONTEND_DIR / "index_v2.html"
    if not index_html.exists():
        index_html = FRONTEND_DIR / "index.html"
    if index_html.exists():
        return FileResponse(index_html, media_type="text/html")
    return {"message": settings.APP_NAME, "version": "0.2.0"}


@app.get("/gallery")
def gallery():
    """返回测试截图画廊"""
    gallery_html = SCREENSHOTS_DIR / "gallery.html"
    if gallery_html.exists():
        return FileResponse(gallery_html, media_type="text/html")
    return {"error": "画廊页面不存在"}


@app.get("/health")
def health():
    return {"status": "ok"}
