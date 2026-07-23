# Backend Scaffold Specification — Spiral 1

> **SDD Phase**: Specification  
> **Sprint**: Spiral 1 — 基础骨架  
> **Author**: Backend Engineer (AI)  
> **Date**: 2026-07-22  
> **Status**: Draft  

---

## 1. 功能描述

本文档定义"安置帮教智能台账系统"后端基础骨架的完整规格，包括项目目录结构、依赖管理、配置管理、FastAPI 应用初始化、中间件配置。目标是在 Spiral 1 结束时，拥有一个可运行的、结构清晰的后端工程骨架，为后续功能开发提供坚实基础。

---

## 2. 项目目录结构

```
backend/
├── pyproject.toml                  # 项目元数据与依赖声明
├── requirements.txt                # pip 冻结依赖（生产环境锁文件）
├── .env.example                    # 环境变量示例
├── .gitignore
├── README.md
├── alembic.ini                     # 数据库迁移配置（Spiral 1 可选）
├── alembic/                        # 迁移脚本目录
│   └── versions/
├── app/
│   ├── __init__.py
│   ├── main.py                     # FastAPI 应用入口
│   ├── config.py                   # 配置管理（Pydantic Settings）
│   ├── database.py                 # 数据库引擎与会话管理
│   ├── dependencies.py             # 公共依赖注入
│   ├── exceptions.py               # 全局异常定义与处理器
│   ├── models/                     # SQLModel 数据模型
│   │   ├── __init__.py
│   │   ├── person.py
│   │   ├── visit.py
│   │   ├── edit_log.py
│   │   ├── user.py
│   │   └── file.py
│   ├── schemas/                    # Pydantic 请求/响应模型
│   │   ├── __init__.py
│   │   ├── person.py
│   │   ├── auth.py
│   │   └── common.py
│   ├── api/                        # 路由模块
│   │   ├── __init__.py
│   │   ├── router.py               # 总路由注册
│   │   ├── auth.py
│   │   └── persons.py
│   ├── admin/                      # SQLAdmin 配置
│   │   ├── __init__.py
│   │   └── views.py
│   ├── services/                   # 业务逻辑层
│   │   ├── __init__.py
│   │   ├── person_service.py
│   │   └── auth_service.py
│   └── utils/                      # 工具函数
│       ├── __init__.py
│       └── logging.py
└── tests/                          # 测试目录
    ├── __init__.py
    ├── conftest.py                 # pytest fixtures
    ├── test_api/
    │   ├── __init__.py
    │   ├── test_auth.py
    │   └── test_persons.py
    ├── test_models/
    │   └── __init__.py
    └── test_services/
        └── __init__.py
```

---

## 3. 依赖管理

### 3.1 pyproject.toml

```toml
[project]
name = "anzhi-bangjiao-backend"
version = "0.1.0"
description = "安置帮教智能台账系统 - 后端服务"
requires-python = ">=3.11"
dependencies = [
    "fastapi>=0.115.0",
    "uvicorn[standard]>=0.30.0",
    "sqlmodel>=0.0.22",
    "aiosqlite>=0.20.0",
    "sqladmin>=0.19.0",
    "fastapi-users[sqlalchemy]>=13.0.0",
    "python-jose[cryptography]>=3.3.0",
    "passlib[bcrypt]>=1.7.4",
    "python-multipart>=0.0.9",
    "pydantic-settings>=2.5.0",
    "httpx>=0.27.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0.0",
    "pytest-asyncio>=0.24.0",
    "httpx>=0.27.0",
    "ruff>=0.6.0",
    "mypy>=1.11.0",
]

[tool.pytest.ini_options]
asyncio_mode = "auto"
testpaths = ["tests"]

[tool.ruff]
line-length = 88
target-version = "py311"
```

### 3.2 依赖说明

| 包名 | 用途 | 选型理由 |
|------|------|---------|
| FastAPI | Web 框架 | 异步、自动 OpenAPI 文档、Pydantic 原生集成 |
| SQLModel | ORM | Pydantic + SQLAlchemy 融合，减少模型重复定义 |
| SQLAdmin | 管理后台 | 与 SQLModel/SQLAlchemy 兼容，开箱即用 |
| FastAPI-Users | 用户认证 | 提供注册/登录/JWT 等完整认证流程 |
| python-jose | JWT | FastAPI-Users 底层 JWT 实现 |
| passlib | 密码哈希 | bcrypt 支持 |
| aiosqlite | 异步 SQLite | 与 async FastAPI 配合 |

---

## 4. 配置管理

### 4.1 config.py — Pydantic Settings

```python
from pydantic_settings import BaseSettings
from pathlib import Path

class Settings(BaseSettings):
    # 应用配置
    APP_NAME: str = "安置帮教智能台账系统"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = False

    # 数据库配置
    DATABASE_URL: str = "sqlite+aiosqlite:///./data/app.db"
    DATABASE_ECHO: bool = False

    # JWT 配置
    JWT_SECRET: str = "change-me-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_LIFETIME_SECONDS: int = 3600  # 1小时

    # CORS 配置
    CORS_ORIGINS: list[str] = ["http://localhost:3000", "http://localhost:5173"]
    CORS_ALLOW_CREDENTIALS: bool = True

    # 文件存储
    UPLOAD_DIR: Path = Path("./data/uploads")
    MAX_UPLOAD_SIZE: int = 10 * 1024 * 1024  # 10MB

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}
```

### 4.2 .env.example

```env
# 应用
APP_NAME=安置帮教智能台账系统
DEBUG=false

# 数据库
DATABASE_URL=sqlite+aiosqlite:///./data/app.db
DATABASE_ECHO=false

# JWT（生产环境必须更换！）
JWT_SECRET=your-super-secret-key-here
JWT_LIFETIME_SECONDS=3600

# CORS
CORS_ORIGINS=["http://localhost:3000"]

# 文件
UPLOAD_DIR=./data/uploads
MAX_UPLOAD_SIZE=10485760
```

---

## 5. FastAPI 应用初始化

### 5.1 main.py — 应用入口

```python
from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.config import Settings
from app.database import init_db
from app.api.router import api_router
from app.admin.views import setup_admin
from app.exceptions import register_exception_handlers
from app.middleware import setup_middleware

settings = Settings()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时初始化数据库
    await init_db()
    # 创建默认管理员（首次运行）
    await create_default_admin()
    yield
    # 关闭时清理资源

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
)

# 注册中间件
setup_middleware(app, settings)

# 注册路由
app.include_router(api_router, prefix="/api")

# 注册异常处理器
register_exception_handlers(app)

# 配置 SQLAdmin
setup_admin(app)
```

### 5.2 database.py — 数据库引擎

```python
from sqlmodel import SQLModel
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.orm import sessionmaker
from app.config import Settings

settings = Settings()

engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DATABASE_ECHO,
)

async_session_factory = sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)

async def init_db():
    """创建所有表（开发阶段，生产用 Alembic）"""
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)

async def get_session() -> AsyncSession:
    """依赖注入：获取数据库会话"""
    async with async_session_factory() as session:
        yield session
```

---

## 6. 中间件配置

### 6.1 CORS 中间件

```python
from fastapi.middleware.cors import CORSMiddleware

def setup_middleware(app, settings):
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
        allow_methods=["*"],
        allow_headers=["*"],
    )
```

### 6.2 日志中间件

```python
import time
import logging
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request

logger = logging.getLogger("app.access")

class AccessLogMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start = time.perf_counter()
        response = await call_next(request)
        elapsed = (time.perf_counter() - start) * 1000
        logger.info(
            "%s %s → %d (%.1fms)",
            request.method,
            request.url.path,
            response.status_code,
            elapsed,
        )
        return response
```

### 6.3 全局异常处理

```python
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

class AppException(Exception):
    def __init__(self, code: str, message: str, status_code: int = 400):
        self.code = code
        self.message = message
        self.status_code = status_code

def register_exception_handlers(app: FastAPI):
    @app.exception_handler(AppException)
    async def app_exception_handler(request: Request, exc: AppException):
        return JSONResponse(
            status_code=exc.status_code,
            content={"code": exc.code, "message": exc.message, "data": None},
        )

    @app.exception_handler(Exception)
    async def generic_exception_handler(request: Request, exc: Exception):
        return JSONResponse(
            status_code=500,
            content={"code": "INTERNAL_ERROR", "message": "服务器内部错误", "data": None},
        )
```

---

## 7. 错误码定义

| 错误码 | HTTP 状态码 | 说明 |
|--------|------------|------|
| `VALIDATION_ERROR` | 422 | 请求参数校验失败 |
| `NOT_FOUND` | 404 | 资源不存在 |
| `UNAUTHORIZED` | 401 | 未认证 |
| `FORBIDDEN` | 403 | 无权限 |
| `CONFLICT` | 409 | 资源冲突（如重复数据） |
| `INTERNAL_ERROR` | 500 | 服务器内部错误 |

---

## 8. 统一响应格式

```json
{
  "code": "SUCCESS",
  "message": "操作成功",
  "data": { ... }
}
```

分页响应：

```json
{
  "code": "SUCCESS",
  "message": "操作成功",
  "data": {
    "items": [ ... ],
    "total": 100,
    "page": 1,
    "page_size": 20
  }
}
```

---

## 9. 验收标准

1. **AC-1**: `uvicorn app.main:app` 启动无报错，访问 `/api/docs` 看到 Swagger UI
2. **AC-2**: 数据库文件 `data/app.db` 自动生成，包含所有表
3. **AC-3**: CORS 配置生效，前端 `localhost:3000` 可跨域访问
4. **AC-4**: 访问日志正确输出到控制台
5. **AC-5**: 未捕获异常返回统一 JSON 格式而非 HTML
6. **AC-6**: `.env.example` 可复制为 `.env` 后正常启动

---

## 10. 测试用例清单

| 编号 | 测试用例 | 类型 | 预期结果 |
|------|---------|------|---------|
| T-001 | 应用启动 | 集成 | 无异常，返回 200 |
| T-002 | OpenAPI 文档可访问 | 集成 | GET /api/docs → 200 |
| T-003 | 数据库表创建 | 集成 | 表存在且字段正确 |
| T-004 | CORS 预检请求 | 集成 | OPTIONS → 200，包含正确 Header |
| T-005 | 异常返回格式 | 单元 | 触发异常 → JSON 格式 |
| T-006 | 配置加载 | 单元 | .env 值正确覆盖默认值 |
| T-007 | 日志中间件 | 集成 | 请求日志输出正确格式 |

---

## 11. 实现优先级

1. **P0 (必须)**: 目录结构、config.py、database.py、main.py
2. **P1 (重要)**: 中间件、异常处理、统一响应
3. **P2 (可选)**: Alembic 迁移配置（可用 SQLModel 自动建表替代）
