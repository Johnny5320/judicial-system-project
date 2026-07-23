# Person CRUD API Specification — Spiral 1

> **SDD Phase**: Specification  
> **Sprint**: Spiral 1 — 基础骨架  
> **Author**: Backend Engineer (AI)  
> **Date**: 2026-07-22  
> **Status**: Draft  

---

## 1. 功能描述

本文档定义"安置帮教智能台账系统"人员管理 CRUD（增删改查）API 的完整规格。以 `persons` 表为核心，提供列表查询（分页、筛选、排序）、详情查看、新增、修改、删除（软删除）五个端点。所有接口需携带 JWT Token 认证。修改操作自动记录 `edit_logs` 实现留痕。

---

## 2. 统一响应格式

```json
{
  "code": "SUCCESS",
  "message": "操作成功",
  "data": { ... }
}
```

分页响应（列表接口）：

```json
{
  "code": "SUCCESS",
  "message": "操作成功",
  "data": {
    "items": [ ... ],
    "total": 100,
    "page": 1,
    "page_size": 20,
    "total_pages": 5
  }
}
```

---

## 3. API 端点详细规格

### 3.1 GET /api/persons — 人员列表

**功能描述**：分页查询人员列表，支持多维度筛选、模糊搜索、排序。默认过滤已删除记录。

**请求**：

```http
GET /api/persons?page=1&page_size=20&category=刑满释放&risk_level=高&keyword=张 HTTP/1.1
Authorization: Bearer <token>
```

**查询参数**：

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `page` | int | 否 | 1 | 页码（≥1） |
| `page_size` | int | 否 | 20 | 每页条数（1-100） |
| `keyword` | string | 否 | — | 关键词搜索（姓名、身份证号模糊匹配） |
| `category` | string | 否 | — | 类别筛选 |
| `risk_level` | string | 否 | — | 风险等级筛选：高/中/低 |
| `help_status` | string | 否 | — | 帮教状态筛选：在管/已解管/脱管 |
| `is_key_person` | bool | 否 | — | 是否重点人员 |
| `employment_status` | string | 否 | — | 就业状态筛选 |
| `created_by` | int | 否 | — | 创建人 ID |
| `sort_by` | string | 否 | "created_at" | 排序字段 |
| `sort_order` | string | 否 | "desc" | 排序方向：asc/desc |

**可排序字段**：`name`, `created_at`, `updated_at`, `release_date`, `risk_level`

**成功响应 (200)**：

```json
{
  "code": "SUCCESS",
  "message": "操作成功",
  "data": {
    "items": [
      {
        "id": 1,
        "name": "张三",
        "gender": "男",
        "id_number": "310101199001011234",
        "category": "刑满释放",
        "risk_level": "高",
        "help_status": "在管",
        "is_key_person": true,
        "phone": "13800138000",
        "release_date": "2025-06-15",
        "created_at": "2026-07-01T10:00:00",
        "updated_at": "2026-07-20T14:30:00"
      }
    ],
    "total": 100,
    "page": 1,
    "page_size": 20,
    "total_pages": 5
  }
}
```

> **注意**：列表响应只返回摘要字段，详情字段在 GET /api/persons/:id 中返回。

**列表摘要字段**（12 个）：
`id`, `name`, `gender`, `id_number`, `category`, `risk_level`, `help_status`, `is_key_person`, `phone`, `release_date`, `created_at`, `updated_at`

---

### 3.2 GET /api/persons/:id — 人员详情

**功能描述**：获取指定人员的完整信息。已删除记录不可查看。

**请求**：

```http
GET /api/persons/1 HTTP/1.1
Authorization: Bearer <token>
```

**路径参数**：

| 参数 | 类型 | 说明 |
|------|------|------|
| `id` | int | 人员 ID |

**成功响应 (200)**：

```json
{
  "code": "SUCCESS",
  "message": "操作成功",
  "data": {
    "id": 1,
    "name": "张三",
    "gender": "男",
    "id_number": "310101199001011234",
    "birth_date": "1990-01-01",
    "ethnicity": "汉族",
    "phone": "13800138000",
    "address": "上海市浦东新区XX路XX号",
    "current_address": "上海市浦东新区YY路YY号",
    "category": "刑满释放",
    "release_date": "2025-06-15",
    "crime_type": "盗窃罪",
    "sentence": "有期徒刑三年",
    "prison_name": "XX监狱",
    "risk_level": "高",
    "is_key_person": true,
    "help_status": "在管",
    "employment_status": "就业",
    "employer": "XX建材公司",
    "education_level": "初中",
    "marital_status": "已婚",
    "has_minor_children": true,
    "is_low_income": false,
    "is_disabled": false,
    "has_mental_illness": false,
    "guardian_name": "李四",
    "guardian_phone": "13900139000",
    "remark": "重点关注对象，需定期走访",
    "photo_url": "/uploads/persons/1/photo.jpg",
    "created_at": "2026-07-01T10:00:00",
    "updated_at": "2026-07-20T14:30:00",
    "created_by": 1,
    "created_by_name": "管理员"
  }
}
```

**错误响应**：

| 场景 | HTTP 状态码 | code | message |
|------|------------|------|---------|
| 记录不存在 | 404 | `PERSON_NOT_FOUND` | 人员记录不存在 |
| 记录已删除 | 404 | `PERSON_NOT_FOUND` | 人员记录不存在 |

---

### 3.3 POST /api/persons — 新增人员

**功能描述**：创建新的人员记录。身份证号必须唯一。创建成功后自动写入 `edit_logs`。

**请求**：

```http
POST /api/persons HTTP/1.1
Authorization: Bearer <token>
Content-Type: application/json

{
  "name": "张三",
  "gender": "男",
  "id_number": "310101199001011234",
  "birth_date": "1990-01-01",
  "category": "刑满释放",
  "risk_level": "高",
  "phone": "13800138000"
}
```

**请求体字段**：

| 字段 | 类型 | 必填 | 约束 | 说明 |
|------|------|------|------|------|
| `name` | string | ✅ | max 50 | 姓名 |
| `gender` | string | ✅ | 枚举 | 男/女 |
| `id_number` | string | ✅ | 18位，唯一 | 身份证号 |
| `birth_date` | string(date) | 否 | — | 出生日期 |
| `ethnicity` | string | 否 | max 20 | 民族 |
| `phone` | string | 否 | max 20 | 联系电话 |
| `address` | string | 否 | max 200 | 户籍地址 |
| `current_address` | string | 否 | max 200 | 现住地址 |
| `category` | string | ✅ | 枚举 | 类别 |
| `release_date` | string(date) | 否 | — | 释放日期 |
| `crime_type` | string | 否 | max 100 | 罪名 |
| `sentence` | string | 否 | max 100 | 刑期 |
| `prison_name` | string | 否 | max 100 | 原服刑单位 |
| `risk_level` | string | ✅ | 枚举，默认"低" | 风险等级 |
| `is_key_person` | bool | 否 | 默认 false | 重点人员 |
| `help_status` | string | ✅ | 枚举，默认"在管" | 帮教状态 |
| `employment_status` | string | 否 | 枚举 | 就业状态 |
| `employer` | string | 否 | max 100 | 工作单位 |
| `education_level` | string | 否 | 枚举 | 文化程度 |
| `marital_status` | string | 否 | 枚举 | 婚姻状况 |
| `has_minor_children` | bool | 否 | 默认 false | 有未成年子女 |
| `is_low_income` | bool | 否 | 默认 false | 低保/低收入 |
| `is_disabled` | bool | 否 | 默认 false | 残疾 |
| `has_mental_illness` | bool | 否 | 默认 false | 精神障碍 |
| `guardian_name` | string | 否 | max 50 | 监护人姓名 |
| `guardian_phone` | string | 否 | max 20 | 监护人电话 |
| `remark` | string | 否 | — | 备注 |

**成功响应 (201)**：

```json
{
  "code": "SUCCESS",
  "message": "人员创建成功",
  "data": {
    "id": 1,
    "name": "张三",
    "id_number": "310101199001011234",
    "...": "..."
  }
}
```

**错误响应**：

| 场景 | HTTP 状态码 | code | message |
|------|------------|------|---------|
| 身份证号重复 | 409 | `PERSON_DUPLICATE_ID` | 该身份证号已存在 |
| 必填字段缺失 | 422 | `VALIDATION_ERROR` | 请求参数校验失败 |
| 身份证号格式错误 | 422 | `VALIDATION_ERROR` | 身份证号格式不正确 |
| 枚举值无效 | 422 | `VALIDATION_ERROR` | 字段值不在允许范围内 |

**身份证号校验规则**：
- 长度 18 位
- 前 17 位为数字，最后一位为数字或 X
- 可选：校验码验证（加权求和算法）

---

### 3.4 PUT /api/persons/:id — 修改人员

**功能描述**：修改指定人员的信息。只允许修改 `name` 等业务字段，不允许修改 `id`、`created_at`、`created_by`。修改前自动对比新旧值，差异字段写入 `edit_logs`。

**请求**：

```http
PUT /api/persons/1 HTTP/1.1
Authorization: Bearer <token>
Content-Type: application/json

{
  "risk_level": "中",
  "employment_status": "就业",
  "employer": "XX建材公司",
  "remark": "已找到工作，风险等级下调"
}
```

**请求体**：与 POST 相同字段定义，但所有字段均为**可选**（PATCH 语义），只传需要修改的字段。

**成功响应 (200)**：

```json
{
  "code": "SUCCESS",
  "message": "人员信息更新成功",
  "data": {
    "id": 1,
    "name": "张三",
    "risk_level": "中",
    "updated_at": "2026-07-22T17:00:00",
    "...": "..."
  }
}
```

**修改留痕逻辑**：

```python
async def update_person_with_logging(
    person_id: int,
    update_data: dict,
    operator: User,
    session: AsyncSession,
):
    person = await get_person_or_404(person_id, session)
    old_values = {}
    new_values = {}

    for field, new_val in update_data.items():
        old_val = getattr(person, field)
        if old_val != new_val:
            old_values[field] = str(old_val)
            new_values[field] = str(new_val)
            setattr(person, field, new_val)

    if old_values:
        person.updated_at = datetime.utcnow()
        session.add(person)

        # 写入 edit_logs
        for field in old_values:
            log = EditLog(
                entity_type="person",
                entity_id=person.id,
                action="update",
                field_name=field,
                old_value=old_values[field],
                new_value=new_values[field],
                operator_id=operator.id,
                operator_name=operator.real_name,
            )
            session.add(log)

        await session.commit()
```

**错误响应**：

| 场景 | HTTP 状态码 | code | message |
|------|------------|------|---------|
| 记录不存在 | 404 | `PERSON_NOT_FOUND` | 人员记录不存在 |
| 修改身份证号为已存在值 | 409 | `PERSON_DUPLICATE_ID` | 该身份证号已存在 |
| 字段校验失败 | 422 | `VALIDATION_ERROR` | 请求参数校验失败 |

---

### 3.5 DELETE /api/persons/:id — 删除人员（软删除）

**功能描述**：软删除指定人员。设置 `is_deleted = True`，不物理删除数据。需要副所长及以上权限。

**请求**：

```http
DELETE /api/persons/1 HTTP/1.1
Authorization: Bearer <token>
```

**路径参数**：

| 参数 | 类型 | 说明 |
|------|------|------|
| `id` | int | 人员 ID |

**成功响应 (200)**：

```json
{
  "code": "SUCCESS",
  "message": "人员删除成功",
  "data": null
}
```

**权限要求**：`role >= vice_director`（副所长及以上）

**错误响应**：

| 场景 | HTTP 状态码 | code | message |
|------|------------|------|---------|
| 记录不存在 | 404 | `PERSON_NOT_FOUND` | 人员记录不存在 |
| 记录已删除 | 404 | `PERSON_NOT_FOUND` | 人员记录不存在 |
| 权限不足 | 403 | `FORBIDDEN` | 权限不足 |

---

## 4. 搜索参数设计

### 4.1 关键词搜索逻辑

```python
def apply_keyword_filter(query, keyword: str):
    """模糊搜索：姓名、身份证号、电话"""
    if keyword:
        like_pattern = f"%{keyword}%"
        query = query.where(
            or_(
                Person.name.ilike(like_pattern),
                Person.id_number.ilike(like_pattern),
                Person.phone.ilike(like_pattern),
            )
        )
    return query
```

### 4.2 筛选条件组合

```python
def apply_filters(query, filters: dict):
    """组合筛选条件"""
    if filters.get("category"):
        query = query.where(Person.category == filters["category"])
    if filters.get("risk_level"):
        query = query.where(Person.risk_level == filters["risk_level"])
    if filters.get("help_status"):
        query = query.where(Person.help_status == filters["help_status"])
    if filters.get("is_key_person") is not None:
        query = query.where(Person.is_key_person == filters["is_key_person"])
    # 默认过滤已删除
    query = query.where(Person.is_deleted == False)
    return query
```

### 4.3 排序逻辑

```python
SORTABLE_FIELDS = {
    "name": Person.name,
    "created_at": Person.created_at,
    "updated_at": Person.updated_at,
    "release_date": Person.release_date,
    "risk_level": Person.risk_level,
}

def apply_sorting(query, sort_by: str, sort_order: str):
    field = SORTABLE_FIELDS.get(sort_by, Person.created_at)
    if sort_order == "asc":
        query = query.order_by(field.asc())
    else:
        query = query.order_by(field.desc())
    return query
```

---

## 5. Pydantic Schema 定义

```python
from pydantic import BaseModel, Field, field_validator
from datetime import date, datetime
from typing import Optional
import re

class PersonCreate(BaseModel):
    name: str = Field(..., max_length=50)
    gender: str = Field(...)
    id_number: str = Field(..., max_length=18)
    birth_date: Optional[date] = None
    ethnicity: Optional[str] = Field(None, max_length=20)
    phone: Optional[str] = Field(None, max_length=20)
    address: Optional[str] = Field(None, max_length=200)
    current_address: Optional[str] = Field(None, max_length=200)
    category: str = Field(...)
    release_date: Optional[date] = None
    crime_type: Optional[str] = Field(None, max_length=100)
    sentence: Optional[str] = Field(None, max_length=100)
    prison_name: Optional[str] = Field(None, max_length=100)
    risk_level: str = Field(default="低")
    is_key_person: bool = False
    help_status: str = Field(default="在管")
    # ... 其余字段同上

    @field_validator("id_number")
    @classmethod
    def validate_id_number(cls, v):
        if not re.match(r"^\d{17}[\dX]$", v):
            raise ValueError("身份证号格式不正确")
        return v

    @field_validator("gender")
    @classmethod
    def validate_gender(cls, v):
        if v not in ("男", "女"):
            raise ValueError("性别只能是 男 或 女")
        return v

class PersonUpdate(BaseModel):
    """所有字段可选，PATCH 语义"""
    name: Optional[str] = Field(None, max_length=50)
    gender: Optional[str] = None
    # ... 所有 PersonCreate 字段均变为 Optional
    id_number: Optional[str] = None  # 修改身份证号需特殊校验

class PersonSummary(BaseModel):
    """列表返回摘要"""
    id: int
    name: str
    gender: str
    id_number: str
    category: str
    risk_level: str
    help_status: str
    is_key_person: bool
    phone: Optional[str]
    release_date: Optional[date]
    created_at: datetime
    updated_at: datetime

class PersonDetail(PersonSummary):
    """详情返回完整信息"""
    birth_date: Optional[date]
    ethnicity: Optional[str]
    address: Optional[str]
    current_address: Optional[str]
    crime_type: Optional[str]
    sentence: Optional[str]
    prison_name: Optional[str]
    employment_status: Optional[str]
    employer: Optional[str]
    education_level: Optional[str]
    marital_status: Optional[str]
    has_minor_children: bool
    is_low_income: bool
    is_disabled: bool
    has_mental_illness: bool
    guardian_name: Optional[str]
    guardian_phone: Optional[str]
    remark: Optional[str]
    photo_url: Optional[str]
    created_by: Optional[int]
    created_by_name: Optional[str]

class PaginationData(BaseModel):
    items: list[PersonSummary]
    total: int
    page: int
    page_size: int
    total_pages: int
```

---

## 6. 错误码定义

| 错误码 | HTTP 状态码 | 说明 |
|--------|------------|------|
| `PERSON_NOT_FOUND` | 404 | 人员记录不存在 |
| `PERSON_DUPLICATE_ID` | 409 | 身份证号已存在 |
| `VALIDATION_ERROR` | 422 | 请求参数校验失败 |
| `UNAUTHORIZED` | 401 | 未认证 |
| `FORBIDDEN` | 403 | 权限不足 |
| `INTERNAL_ERROR` | 500 | 服务器内部错误 |

---

## 7. 业务规则

1. **身份证号唯一性**：新增和修改时校验，返回 `PERSON_DUPLICATE_ID` 错误
2. **软删除过滤**：所有查询接口默认过滤 `is_deleted = True` 的记录
3. **修改留痕**：PUT 接口自动对比新旧值，差异写入 `edit_logs`
4. **级联删除**：软删除 person 时，关联的 visits 和 files 不删除（保留历史）
5. **创建人自动填充**：POST 接口自动将 `created_by` 设为当前用户 ID
6. **时间戳自动维护**：`created_at` 创建时自动填充，`updated_at` 修改时自动更新

---

## 8. 验收标准

1. **AC-1**: GET /api/persons 返回分页数据，total 准确
2. **AC-2**: 搜索关键词能匹配姓名、身份证号、电话
3. **AC-3**: 组合筛选条件生效，结果正确
4. **AC-4**: POST /api/persons 创建成功返回 201，重复身份证号返回 409
5. **AC-5**: PUT /api/persons/:id 修改成功，差异写入 edit_logs
6. **AC-6**: DELETE /api/persons/:id 软删除成功，列表不再显示
7. **AC-7**: 详情接口返回全部 33 个字段
8. **AC-8**: 所有接口需认证，无 Token 返回 401
9. **AC-9**: 删除接口权限校验，staff 角色返回 403

---

## 9. 测试用例清单

| 编号 | 测试用例 | 类型 | 预期结果 |
|------|---------|------|---------|
| T-301 | 获取人员列表（默认分页） | 集成 | 200, items 数组, total 正确 |
| T-302 | 分页参数边界（page=0） | 集成 | 422 或自动修正为 1 |
| T-303 | 关键词搜索 | 集成 | 模糊匹配 name/id_number/phone |
| T-304 | 组合筛选 | 集成 | category + risk_level 同时生效 |
| T-305 | 排序 | 集成 | sort_by=name, sort_order=asc |
| T-306 | 获取人员详情 | 集成 | 200, 全部字段 |
| T-307 | 获取不存在人员 | 集成 | 404, PERSON_NOT_FOUND |
| T-308 | 获取已删除人员 | 集成 | 404, PERSON_NOT_FOUND |
| T-309 | 新增人员（完整字段） | 集成 | 201, 返回完整记录 |
| T-310 | 新增人员（必填字段） | 集成 | 201, 默认值正确 |
| T-311 | 新增重复身份证号 | 集成 | 409, PERSON_DUPLICATE_ID |
| T-312 | 身份证号格式校验 | 单元 | 17位/19位/含字母 → 校验失败 |
| T-313 | 修改单个字段 | 集成 | 200, 字段更新成功 |
| T-314 | 修改多个字段 | 集成 | 200, 全部更新 |
| T-315 | 修改留痕验证 | 集成 | edit_logs 有对应记录 |
| T-316 | 修改未变更字段 | 集成 | 无 edit_log 产生 |
| T-317 | 软删除 | 集成 | 200, 列表不再显示 |
| T-318 | staff 角色删除 | 集成 | 403, FORBIDDEN |
| T-319 | vice_director 删除 | 集成 | 200, 成功 |
| T-320 | 无认证访问 | 集成 | 401, UNAUTHORIZED |
