# SQLAdmin Setup Specification — Spiral 1

> **SDD Phase**: Specification  
> **Sprint**: Spiral 1 — 基础骨架  
> **Author**: Backend Engineer (AI)  
> **Date**: 2026-07-22  
> **Status**: Draft  

---

## 1. 功能描述

本文档定义"安置帮教智能台账系统"SQLAdmin 管理后台的配置规格。SQLAdmin 是基于 SQLAlchemy/SQLModel 的自动管理后台，提供 Web UI 对数据库进行增删改查操作。Spiral 1 中配置 persons 表的管理视图，包括字段显示/隐藏、搜索配置、导出配置。管理后台仅限 `director`（所长）角色访问。

---

## 2. 访问控制

### 2.1 认证机制

SQLAdmin 内置 `AdminAuth` 接口，我们实现自定义认证类，与 FastAPI-Users 的 JWT 机制集成：

```python
from sqladmin import Admin
from starlette.requests import Request
from starlette.responses import RedirectResponse

class AdminAuth:
    """SQLAdmin 认证后端：复用 FastAPI-Users 的 Session"""

    async def authenticate(self, request: Request) -> bool:
        # 从 Session/Cookie 中验证用户
        user = request.state.user
        if user and user.is_active and user.role == "director":
            return True
        return False

    async def login(self, request: Request) -> bool:
        # 跳转到自定义登录页或使用 SQLAdmin 默认登录
        ...

    async def logout(self, request: Request) -> bool:
        ...
```

### 2.2 访问路径

| 路径 | 说明 |
|------|------|
| `/admin` | 管理后台首页 |
| `/admin/person/list` | 人员列表 |
| `/admin/person/detail/1` | 人员详情 |
| `/admin/person/edit/1` | 编辑人员 |
| `/admin/person/add` | 新增人员 |
| `/admin/visit/list` | 走访记录列表 |
| `/admin/editlog/list` | 修改日志列表 |
| `/admin/user/list` | 用户列表 |
| `/admin/file/list` | 附件列表 |

### 2.3 权限要求

| 角色 | 访问 SQLAdmin |
|------|--------------|
| `staff` | ❌ 禁止 |
| `vice_director` | ❌ 禁止 |
| `director` | ✅ 允许 |

---

## 3. PersonAdmin — 人员管理页面

### 3.1 配置定义

```python
from sqladmin import ModelView
from app.models.person import Person

class PersonAdmin(ModelView, model=Person):
    # 基本信息
    name = "人员管理"
    name_plural = "人员列表"
    icon = "fa-solid fa-users"
    category = "台账管理"

    # 列表页显示字段
    column_list = [
        Person.id,
        Person.name,
        Person.gender,
        Person.id_number,
        Person.category,
        Person.risk_level,
        Person.help_status,
        Person.is_key_person,
        Person.phone,
        Person.release_date,
        Person.created_at,
    ]

    # 详情页显示字段（完整）
    column_details_list = [
        Person.id,
        Person.name,
        Person.gender,
        Person.id_number,
        Person.birth_date,
        Person.ethnicity,
        Person.phone,
        Person.address,
        Person.current_address,
        Person.category,
        Person.release_date,
        Person.crime_type,
        Person.sentence,
        Person.prison_name,
        Person.risk_level,
        Person.is_key_person,
        Person.help_status,
        Person.employment_status,
        Person.employer,
        Person.education_level,
        Person.marital_status,
        Person.has_minor_children,
        Person.is_low_income,
        Person.is_disabled,
        Person.has_mental_illness,
        Person.guardian_name,
        Person.guardian_phone,
        Person.remark,
        Person.photo_url,
        Person.created_at,
        Person.updated_at,
        Person.created_by,
        Person.is_deleted,
    ]

    # 搜索字段
    column_searchable_list = [
        Person.name,
        Person.id_number,
        Person.phone,
    ]

    # 筛选字段（侧边栏过滤器）
    column_filters = [
        Person.category,
        Person.risk_level,
        Person.help_status,
        Person.is_key_person,
        Person.employment_status,
        Person.education_level,
        Person.marital_status,
        Person.is_deleted,
    ]

    # 排序字段
    column_sortable_list = [
        Person.id,
        Person.name,
        Person.created_at,
        Person.updated_at,
        Person.release_date,
        Person.risk_level,
    ]

    # 默认排序
    column_default_sort = [(Person.created_at, True)]  # True = desc

    # 列表页不显示的字段（与 column_list 互补）
    column_details_exclude_list = []

    # 表单字段（新增/编辑时显示）
    column_form_list = [
        "name", "gender", "id_number", "birth_date", "ethnicity",
        "phone", "address", "current_address", "category", "release_date",
        "crime_type", "sentence", "prison_name", "risk_level",
        "is_key_person", "help_status", "employment_status", "employer",
        "education_level", "marital_status", "has_minor_children",
        "is_low_income", "is_disabled", "has_mental_illness",
        "guardian_name", "guardian_phone", "remark",
    ]

    # 只读字段（不可编辑）
    column_form_readonly = ["created_at", "updated_at", "created_by"]

    # 分页配置
    page_size = 20
    page_size_options = [10, 20, 50, 100]

    # 导出配置
    can_export = True
    export_max_rows = 1000
    export_types = ["csv", "xlsx"]

    # 操作权限
    can_create = True
    can_edit = True
    can_delete = True  # SQLAdmin 层面的物理删除，需谨慎
    can_view_details = True

    # 列标签（中文友好显示）
    column_labels = {
        Person.id: "ID",
        Person.name: "姓名",
        Person.gender: "性别",
        Person.id_number: "身份证号",
        Person.birth_date: "出生日期",
        Person.ethnicity: "民族",
        Person.phone: "联系电话",
        Person.address: "户籍地址",
        Person.current_address: "现住地址",
        Person.category: "类别",
        Person.release_date: "释放/解矫日期",
        Person.crime_type: "罪名",
        Person.sentence: "刑期",
        Person.prison_name: "原服刑单位",
        Person.risk_level: "风险等级",
        Person.is_key_person: "重点人员",
        Person.help_status: "帮教状态",
        Person.employment_status: "就业状态",
        Person.employer: "工作单位",
        Person.education_level: "文化程度",
        Person.marital_status: "婚姻状况",
        Person.has_minor_children: "有未成年子女",
        Person.is_low_income: "低保/低收入",
        Person.is_disabled: "残疾",
        Person.has_mental_illness: "精神障碍",
        Person.guardian_name: "监护人姓名",
        Person.guardian_phone: "监护人电话",
        Person.remark: "备注",
        Person.photo_url: "照片",
        Person.created_at: "创建时间",
        Person.updated_at: "更新时间",
        Person.created_by: "创建人",
        Person.is_deleted: "已删除",
    }

    # 列格式化
    column_formatters = {
        Person.risk_level: lambda m, a: {
            "高": "🔴 高",
            "中": "🟡 中",
            "低": "🟢 低",
        }.get(m.risk_level, m.risk_level),
        Person.is_key_person: lambda m, a: "⭐ 是" if m.is_key_person else "否",
        Person.help_status: lambda m, a: {
            "在管": "✅ 在管",
            "已解管": "📋 已解管",
            "脱管": "⚠️ 脱管",
        }.get(m.help_status, m.help_status),
    }
```

---

## 4. VisitAdmin — 走访记录管理

```python
class VisitAdmin(ModelView, model=Visit):
    name = "走访记录"
    name_plural = "走访记录"
    icon = "fa-solid fa-clipboard-list"
    category = "台账管理"

    column_list = [
        Visit.id,
        Visit.person_id,
        Visit.visit_date,
        Visit.visit_type,
        Visit.visitor_name,
        Visit.content,
        Visit.created_at,
    ]

    column_searchable_list = [Visit.visitor_name, Visit.content]
    column_filters = [Visit.visit_type, Visit.visit_date]
    column_sortable_list = [Visit.id, Visit.visit_date, Visit.created_at]
    column_default_sort = [(Visit.visit_date, True)]

    page_size = 20
    can_export = True
    export_types = ["csv"]
```

---

## 5. EditLogAdmin — 修改日志

```python
class EditLogAdmin(ModelView, model=EditLog):
    name = "修改日志"
    name_plural = "修改日志"
    icon = "fa-solid fa-history"
    category = "系统管理"

    column_list = [
        EditLog.id,
        EditLog.entity_type,
        EditLog.entity_id,
        EditLog.action,
        EditLog.field_name,
        EditLog.old_value,
        EditLog.new_value,
        EditLog.operator_name,
        EditLog.created_at,
        EditLog.ip_address,
    ]

    column_searchable_list = [EditLog.operator_name]
    column_filters = [EditLog.entity_type, EditLog.action, EditLog.created_at]
    column_sortable_list = [EditLog.id, EditLog.created_at]
    column_default_sort = [(EditLog.created_at, True)]

    # 修改日志只读，不允许编辑/删除
    can_create = False
    can_edit = False
    can_delete = False
    can_view_details = True

    page_size = 50
```

---

## 6. UserAdmin — 用户管理

```python
class UserAdmin(ModelView, model=User):
    name = "用户管理"
    name_plural = "用户列表"
    icon = "fa-solid fa-user-shield"
    category = "系统管理"

    column_list = [
        User.id,
        User.username,
        User.real_name,
        User.role,
        User.is_active,
        User.is_superuser,
        User.created_at,
        User.last_login_at,
    ]

    column_searchable_list = [User.username, User.real_name]
    column_filters = [User.role, User.is_active]
    column_sortable_list = [User.id, User.created_at]
    column_default_sort = [(User.created_at, True)]

    column_form_list = [
        "username", "real_name", "role", "is_active", "is_superuser",
    ]
    column_form_readonly = ["hashed_password", "created_at", "last_login_at"]

    # 密码字段不显示
    column_details_exclude_list = [User.hashed_password]

    page_size = 20
```

---

## 7. FileAdmin — 附件管理

```python
class FileAdmin(ModelView, model=File):
    name = "附件管理"
    name_plural = "附件列表"
    icon = "fa-solid fa-file"
    category = "台账管理"

    column_list = [
        File.id,
        File.person_id,
        File.file_name,
        File.file_size,
        File.file_type,
        File.category,
        File.uploaded_by,
        File.created_at,
    ]

    column_searchable_list = [File.file_name]
    column_filters = [File.category, File.file_type]
    column_sortable_list = [File.id, File.file_size, File.created_at]
    column_default_sort = [(File.created_at, True)]

    # 附件不允许在后台直接编辑
    can_create = False
    can_edit = False

    page_size = 20
    can_export = True
    export_types = ["csv"]
```

---

## 8. 导出配置

### 8.1 CSV 导出

- 默认导出 `column_list` 中的字段
- 文件名格式：`{model_name}_{date}.csv`
- 最大导出行数：1000 行
- 编码：UTF-8 with BOM（兼容 Excel 中文显示）

### 8.2 Excel 导出（可选增强）

- 使用 `openpyxl` 生成 `.xlsx` 文件
- 自动列宽调整
- 表头冻结
- 数字/日期格式化

---

## 9. Admin 初始化代码

```python
from sqladmin import Admin
from app.database import engine
from app.admin.views import (
    PersonAdmin, VisitAdmin, EditLogAdmin, UserAdmin, FileAdmin,
)

def setup_admin(app):
    admin = Admin(
        app=app,
        engine=engine,
        title="安置帮教管理后台",
        logo_url="/static/logo.png",
        base_url="/admin",
        authentication_backend=AdminAuth(),
    )

    # 注册所有 ModelView
    admin.add_view(PersonAdmin)
    admin.add_view(VisitAdmin)
    admin.add_view(EditLogAdmin)
    admin.add_view(UserAdmin)
    admin.add_view(FileAdmin)

    return admin
```

---

## 10. 验收标准

1. **AC-1**: 访问 `/admin` 显示管理后台首页，需登录
2. **AC-2**: 人员列表页显示 11 个摘要字段，分页正确
3. **AC-3**: 搜索框支持姓名、身份证号、电话搜索
4. **AC-4**: 侧边栏筛选器支持按类别、风险等级等筛选
5. **AC-5**: 详情页显示完整 33 个字段
6. **AC-6**: 列表中的风险等级和帮教状态有颜色/图标标识
7. **AC-7**: CSV 导出正常，中文不乱码
8. **AC-8**: 只有 director 角色可访问，其他角色返回 403
9. **AC-9**: 修改日志页面只读，不可编辑/删除

---

## 11. 测试用例清单

| 编号 | 测试用例 | 类型 | 预期结果 |
|------|---------|------|---------|
| T-401 | 访问 /admin（已认证 director） | 集成 | 200, 显示后台页面 |
| T-402 | 访问 /admin（staff 角色） | 集成 | 403 或重定向登录 |
| T-403 | 访问 /admin（未认证） | 集成 | 重定向到登录页 |
| T-404 | 人员列表页字段显示 | 集成 | 11 个字段正确显示 |
| T-405 | 搜索功能 | 集成 | 搜索"张"返回匹配记录 |
| T-406 | 筛选功能 | 集成 | 筛选 risk_level=高 |
| T-407 | 排序功能 | 集成 | 点击列头排序生效 |
| T-408 | 分页功能 | 集成 | page_size=10, 翻页正确 |
| T-409 | 详情页完整字段 | 集成 | 33 个字段全部显示 |
| T-410 | CSV 导出 | 集成 | 下载 CSV，内容正确 |
| T-411 | 修改日志只读 | 集成 | 无编辑/删除按钮 |
| T-412 | 风险等级格式化 | 集成 | 显示颜色标识 |
