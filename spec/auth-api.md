# Auth API Specification — Spiral 1

> **SDD Phase**: Specification  
> **Sprint**: Spiral 1 — 基础骨架  
> **Author**: Backend Engineer (AI)  
> **Date**: 2026-07-22  
> **Status**: Draft  

---

## 1. 功能描述

本文档定义"安置帮教智能台账系统"用户认证模块的 API 规格。涵盖登录、登出、获取当前用户信息三个端点，基于 JWT Token 机制实现无状态认证。集成 FastAPI-Users 库处理密码哈希、Token 签发与验证。定义三种角色（科员、副所长、所长）的权限矩阵。

---

## 2. 认证流程概览

```
┌─────────┐    POST /api/auth/login     ┌─────────┐
│  Client  │ ──────────────────────────→ │  Server  │
│          │ {username, password}        │          │
│          │ ←────────────────────────── │          │
│          │ {access_token, token_type}  │          │
└─────────┘                              └─────────┘
     │
     │  Authorization: Bearer <token>
     │
     ▼
┌─────────┐    GET /api/auth/me         ┌─────────┐
│  Client  │ ──────────────────────────→ │  Server  │
│          │ ←────────────────────────── │          │
│          │ {user info}                 │          │
└─────────┘                              └─────────┘
```

---

## 3. 角色与权限定义

### 3.1 角色枚举

| 角色代码 | 角色名称 | 说明 |
|----------|---------|------|
| `staff` | 科员 | 基础操作权限 |
| `vice_director` | 副所长 | 科员权限 + 审核 + 部分导出 |
| `director` | 所长 | 全部权限 |

### 3.2 权限矩阵

| 操作 | staff | vice_director | director |
|------|-------|---------------|----------|
| 查看人员列表 | ✅ | ✅ | ✅ |
| 查看人员详情 | ✅ | ✅ | ✅ |
| 新增人员 | ✅ | ✅ | ✅ |
| 修改人员 | ✅ | ✅ | ✅ |
| 删除人员（软删除） | ❌ | ✅ | ✅ |
| 查看修改日志 | ❌ | ✅ | ✅ |
| 导出数据 | ❌ | ✅ | ✅ |
| 用户管理 | ❌ | ❌ | ✅ |
| SQLAdmin 后台 | ❌ | ❌ | ✅ |

---

## 4. API 端点详细规格

### 4.1 POST /api/auth/login

**功能描述**：用户使用用户名和密码登录，验证通过后签发 JWT Access Token。

**请求**：

```http
POST /api/auth/login HTTP/1.1
Content-Type: application/x-www-form-urlencoded

username=zhangsan&password=secret123
```

**请求体（Form Data）**：

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `username` | string | ✅ | 用户名 |
| `password` | string | ✅ | 密码（明文传输，必须 HTTPS） |

**成功响应 (200)**：

```json
{
  "code": "SUCCESS",
  "message": "登录成功",
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "token_type": "bearer",
    "expires_in": 3600,
    "user": {
      "id": 1,
      "username": "zhangsan",
      "real_name": "张三",
      "role": "staff",
      "is_active": true
    }
  }
}
```

**错误响应**：

| 场景 | HTTP 状态码 | code | message |
|------|------------|------|---------|
| 用户名或密码错误 | 401 | `AUTH_INVALID_CREDENTIALS` | 用户名或密码错误 |
| 用户已被禁用 | 403 | `AUTH_USER_INACTIVE` | 账号已被禁用，请联系管理员 |
| 请求参数缺失 | 422 | `VALIDATION_ERROR` | 请求参数校验失败 |

**JWT Payload 结构**：

```json
{
  "sub": "1",
  "username": "zhangsan",
  "role": "staff",
  "exp": 1721647200,
  "iat": 1721643600
}
```

| Claim | 类型 | 说明 |
|-------|------|------|
| `sub` | string | 用户 ID（字符串） |
| `username` | string | 用户名 |
| `role` | string | 角色代码 |
| `exp` | int | 过期时间戳 |
| `iat` | int | 签发时间戳 |

---

### 4.2 POST /api/auth/logout

**功能描述**：登出当前用户。由于使用无状态 JWT，服务端不维护 Token 黑名单（Spiral 1 简化实现），客户端自行丢弃 Token。后续 Spiral 可扩展为 Token 黑名单机制。

**请求**：

```http
POST /api/auth/logout HTTP/1.1
Authorization: Bearer eyJhbGciOiJIUzI1NiIs...
```

**成功响应 (200)**：

```json
{
  "code": "SUCCESS",
  "message": "已登出",
  "data": null
}
```

**错误响应**：

| 场景 | HTTP 状态码 | code | message |
|------|------------|------|---------|
| 未携带 Token | 401 | `UNAUTHORIZED` | 未认证 |

---

### 4.3 GET /api/auth/me

**功能描述**：获取当前登录用户的详细信息。

**请求**：

```http
GET /api/auth/me HTTP/1.1
Authorization: Bearer eyJhbGciOiJIUzI1NiIs...
```

**成功响应 (200)**：

```json
{
  "code": "SUCCESS",
  "message": "操作成功",
  "data": {
    "id": 1,
    "username": "zhangsan",
    "real_name": "张三",
    "role": "staff",
    "role_name": "科员",
    "is_active": true,
    "created_at": "2026-07-01T10:00:00",
    "last_login_at": "2026-07-22T09:30:00"
  }
}
```

**错误响应**：

| 场景 | HTTP 状态码 | code | message |
|------|------------|------|---------|
| Token 无效/过期 | 401 | `AUTH_TOKEN_INVALID` | Token 无效或已过期 |
| 用户已被禁用 | 403 | `AUTH_USER_INACTIVE` | 账号已被禁用 |

---

## 5. Pydantic Schema 定义

```python
from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class LoginRequest(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: "UserInfo"

class UserInfo(BaseModel):
    id: int
    username: str
    real_name: str
    role: str
    role_name: str
    is_active: bool
    created_at: datetime
    last_login_at: Optional[datetime] = None

class ApiResponse(BaseModel):
    code: str
    message: str
    data: Optional[dict | list | None] = None
```

---

## 6. FastAPI-Users 集成方案

### 6.1 集成架构

```
┌─────────────────────────────────────────┐
│              FastAPI App                │
│                                         │
│  ┌──────────────┐  ┌────────────────┐  │
│  │  Auth Router  │  │ FastAPI-Users  │  │
│  │  /api/auth/*  │  │  (底层引擎)     │  │
│  └──────┬───────┘  └───────┬────────┘  │
│         │                  │            │
│         ▼                  ▼            │
│  ┌──────────────────────────────────┐  │
│  │     Custom Auth Backend          │  │
│  │  - JWT Strategy                  │  │
│  │  - Bearer Token Transport        │  │
│  │  - SQLAlchemy User DB Adapter    │  │
│  └──────────────────────────────────┘  │
└─────────────────────────────────────────┘
```

### 6.2 实现要点

```python
from fastapi_users import FastAPIUsers
from fastapi_users.authentication import (
    AuthenticationBackend,
    BearerTransport,
    JWTStrategy,
)
from app.models.user import User
from app.config import Settings

settings = Settings()

# Transport: Bearer Token
bearer_transport = BearerTransport(tokenUrl="api/auth/login")

# Strategy: JWT
def get_jwt_strategy() -> JWTStrategy:
    return JWTStrategy(
        secret=settings.JWT_SECRET,
        lifetime_seconds=settings.JWT_LIFETIME_SECONDS,
        algorithm=settings.JWT_ALGORITHM,
    )

# Backend
auth_backend = AuthenticationBackend(
    name="jwt",
    transport=bearer_transport,
    get_strategy=get_jwt_strategy,
)

# FastAPIUsers 实例
fastapi_users = FastAPIUsers[User, int](
    get_user_manager,
    [auth_backend],
)

# 依赖注入
current_active_user = fastapi_users.current_user(active=True)
current_superuser = fastapi_users.current_user(active=True, superuser=True)
```

### 6.3 自定义路由包装

由于 FastAPI-Users 默认路由路径与我们的规范不一致，我们自定义路由包装：

```python
from fastapi import APIRouter, Depends
from app.dependencies import get_user_manager

router = APIRouter(prefix="/api/auth", tags=["认证"])

@router.post("/login")
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    user_manager = Depends(get_user_manager),
):
    # 自定义登录逻辑：验证密码、签发 Token、返回用户信息
    ...

@router.post("/logout")
async def logout(user: User = Depends(current_active_user)):
    # 客户端丢弃 Token 即可
    return {"code": "SUCCESS", "message": "已登出", "data": None}

@router.get("/me")
async def get_me(user: User = Depends(current_active_user)):
    return {"code": "SUCCESS", "message": "操作成功", "data": user_info_dict(user)}
```

---

## 7. 权限校验中间件

```python
from functools import wraps
from fastapi import HTTPException, status

ROLE_HIERARCHY = {
    "staff": 0,
    "vice_director": 1,
    "director": 2,
}

def require_role(min_role: str):
    """装饰器：要求用户至少具有指定角色"""
    def checker(user: User):
        if ROLE_HIERARCHY.get(user.role, -1) < ROLE_HIERARCHY.get(min_role, 0):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={"code": "FORBIDDEN", "message": "权限不足"},
            )
        return user
    return checker

# 使用示例
@router.delete("/api/persons/{person_id}")
async def delete_person(
    person_id: int,
    user: User = Depends(current_active_user),
):
    require_role("vice_director")(user)  # 至少副所长
    ...
```

---

## 8. 默认管理员账户

系统首次启动时自动创建默认管理员：

| 字段 | 值 |
|------|-----|
| `username` | admin |
| `password` | admin123（强制首次登录修改） |
| `real_name` | 系统管理员 |
| `role` | director |
| `is_superuser` | true |

> ⚠️ **安全要求**：生产环境部署时必须修改默认密码。Spiral 1 可先用此默认值开发。

---

## 9. 安全要求

1. **密码存储**：使用 bcrypt 哈希，禁止明文存储
2. **JWT Secret**：生产环境必须使用强随机字符串，不低于 32 字节
3. **Token 过期**：默认 1 小时，可配置
4. **HTTPS**：生产环境必须启用 HTTPS
5. **暴力破解防护**：Spiral 1 暂不实现，Spiral 2 可加限流

---

## 10. 验收标准

1. **AC-1**: 使用正确用户名密码登录，返回 JWT Token 和用户信息
2. **AC-2**: 使用错误密码登录，返回 401 和明确错误信息
3. **AC-3**: 携带有效 Token 请求 /me，返回当前用户信息
4. **AC-4**: 携带过期 Token 请求 /me，返回 401
5. **AC-5**: 未携带 Token 请求受保护接口，返回 401
6. **AC-6**: 权限不足的用户访问高权限接口，返回 403
7. **AC-7**: 默认管理员可正常登录

---

## 11. 测试用例清单

| 编号 | 测试用例 | 类型 | 预期结果 |
|------|---------|------|---------|
| T-201 | 正确凭据登录 | 集成 | 200, 返回 access_token |
| T-202 | 错误密码登录 | 集成 | 401, AUTH_INVALID_CREDENTIALS |
| T-203 | 不存在用户登录 | 集成 | 401, AUTH_INVALID_CREDENTIALS |
| T-204 | 禁用用户登录 | 集成 | 403, AUTH_USER_INACTIVE |
| T-205 | 获取当前用户 | 集成 | 200, 返回完整用户信息 |
| T-206 | 过期 Token 请求 | 集成 | 401, AUTH_TOKEN_INVALID |
| T-207 | 伪造 Token 请求 | 集成 | 401, AUTH_TOKEN_INVALID |
| T-208 | 无 Token 请求 | 集成 | 401, UNAUTHORIZED |
| T-209 | staff 访问 director 接口 | 集成 | 403, FORBIDDEN |
| T-210 | 登出接口响应 | 集成 | 200, 已登出 |
| T-211 | 默认管理员可登录 | 集成 | admin/admin123 → 200 |
| T-212 | JWT Payload 内容 | 单元 | sub/username/role/exp 正确 |
