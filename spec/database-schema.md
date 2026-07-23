# Database Schema Specification — Spiral 1

> **SDD Phase**: Specification  
> **Sprint**: Spiral 1 — 基础骨架  
> **Author**: Backend Engineer (AI)  
> **Date**: 2026-07-22  
> **Status**: Draft  

---

## 1. 功能描述

本文档定义"安置帮教智能台账系统"的完整数据库 Schema。以 `persons`（人员表）为核心，关联 `visits`（走访记录）、`edit_logs`（修改留痕）、`files`（附件）、`users`（系统用户）四张辅助表。所有表使用 SQLModel 定义，支持 SQLite 作为开发/轻量生产数据库。

---

## 2. ER 关系概览

```
┌──────────┐     1:N     ┌──────────┐
│  users   │────────────→│ edit_logs│
└──────────┘             └──────────┘
     │                        │
     │ 1:N                    │ N:1
     ▼                        ▼
┌──────────┐     1:N     ┌──────────┐
│  persons │────────────→│  visits  │
└──────────┘             └──────────┘
     │
     │ 1:N
     ▼
┌──────────┐
│  files   │
└──────────┘
```

**核心关系：**
- `persons` 1:N `visits` — 一个人员有多条走访记录
- `persons` 1:N `files` — 一个人员有多个附件/扫描件
- `persons` 1:N `edit_logs` — 一个人员的修改历史
- `users` 1:N `edit_logs` — 一个用户执行多次修改

---

## 3. persons 表 — 人员信息（核心表）

人员表是整个台账系统的核心，存储安置帮教对象的完整信息。33 个字段覆盖身份信息、帮扶状态、风险评估等维度。

### 3.1 字段定义

| # | 字段名 | 类型 | 约束 | 默认值 | 说明 |
|---|--------|------|------|--------|------|
| 1 | `id` | INTEGER | PK, AUTOINCREMENT | — | 主键 |
| 2 | `name` | VARCHAR(50) | NOT NULL | — | 姓名 |
| 3 | `gender` | VARCHAR(2) | NOT NULL | — | 性别：男/女 |
| 4 | `id_number` | VARCHAR(18) | UNIQUE, NOT NULL | — | 身份证号（18位） |
| 5 | `birth_date` | DATE | — | NULL | 出生日期 |
| 6 | `ethnicity` | VARCHAR(20) | — | NULL | 民族 |
| 7 | `phone` | VARCHAR(20) | — | NULL | 联系电话 |
| 8 | `address` | VARCHAR(200) | — | NULL | 户籍地址 |
| 9 | `current_address` | VARCHAR(200) | — | NULL | 现住地址 |
| 10 | `category` | VARCHAR(20) | NOT NULL | — | 类别：刑满释放/解除矫正/解除强制隔离戒毒 |
| 11 | `release_date` | DATE | — | NULL | 释放/解矫日期 |
| 12 | `crime_type` | VARCHAR(100) | — | NULL | 罪名/案由 |
| 13 | `sentence` | VARCHAR(100) | — | NULL | 刑期/处罚 |
| 14 | `prison_name` | VARCHAR(100) | — | NULL | 原服刑/羁押单位 |
| 15 | `risk_level` | VARCHAR(10) | NOT NULL | "低" | 风险等级：高/中/低 |
| 16 | `is_key_person` | BOOLEAN | NOT NULL | FALSE | 是否重点人员 |
| 17 | `help_status` | VARCHAR(20) | NOT NULL | "在管" | 帮教状态：在管/已解管/脱管 |
| 18 | `employment_status` | VARCHAR(20) | — | NULL | 就业状态：就业/无业/务农/退休 |
| 19 | `employer` | VARCHAR(100) | — | NULL | 工作单位 |
| 20 | `education_level` | VARCHAR(20) | — | NULL | 文化程度：小学/初中/高中/大专/本科/研究生 |
| 21 | `marital_status` | VARCHAR(10) | — | NULL | 婚姻状况：未婚/已婚/离异/丧偶 |
| 22 | `has_minor_children` | BOOLEAN | — | FALSE | 是否有未成年子女 |
| 23 | `is_low_income` | BOOLEAN | — | FALSE | 是否低保/低收入 |
| 24 | `is_disabled` | BOOLEAN | — | FALSE | 是否残疾 |
| 25 | `has_mental_illness` | BOOLEAN | — | FALSE | 是否精神障碍 |
| 26 | `guardian_name` | VARCHAR(50) | — | NULL | 监护人/家属姓名 |
| 27 | `guardian_phone` | VARCHAR(20) | — | NULL | 监护人/家属电话 |
| 28 | `remark` | TEXT | — | NULL | 备注 |
| 29 | `photo_url` | VARCHAR(500) | — | NULL | 照片路径 |
| 30 | `created_at` | DATETIME | NOT NULL | CURRENT_TIMESTAMP | 创建时间 |
| 31 | `updated_at` | DATETIME | NOT NULL | CURRENT_TIMESTAMP | 更新时间 |
| 32 | `created_by` | INTEGER | FK → users.id | NULL | 创建人 |
| 33 | `is_deleted` | BOOLEAN | NOT NULL | FALSE | 软删除标记 |

### 3.2 SQLModel 定义

```python
from datetime import date, datetime
from typing import Optional
from sqlmodel import SQLModel, Field

class Person(SQLModel, table=True):
    __tablename__ = "persons"

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=50, nullable=False)
    gender: str = Field(max_length=2, nullable=False)
    id_number: str = Field(max_length=18, unique=True, nullable=False, index=True)
    birth_date: Optional[date] = None
    ethnicity: Optional[str] = Field(default=None, max_length=20)
    phone: Optional[str] = Field(default=None, max_length=20)
    address: Optional[str] = Field(default=None, max_length=200)
    current_address: Optional[str] = Field(default=None, max_length=200)
    category: str = Field(max_length=20, nullable=False)
    release_date: Optional[date] = None
    crime_type: Optional[str] = Field(default=None, max_length=100)
    sentence: Optional[str] = Field(default=None, max_length=100)
    prison_name: Optional[str] = Field(default=None, max_length=100)
    risk_level: str = Field(max_length=10, nullable=False, default="低")
    is_key_person: bool = Field(default=False, nullable=False)
    help_status: str = Field(max_length=20, nullable=False, default="在管")
    employment_status: Optional[str] = Field(default=None, max_length=20)
    employer: Optional[str] = Field(default=None, max_length=100)
    education_level: Optional[str] = Field(default=None, max_length=20)
    marital_status: Optional[str] = Field(default=None, max_length=10)
    has_minor_children: bool = Field(default=False)
    is_low_income: bool = Field(default=False)
    is_disabled: bool = Field(default=False)
    has_mental_illness: bool = Field(default=False)
    guardian_name: Optional[str] = Field(default=None, max_length=50)
    guardian_phone: Optional[str] = Field(default=None, max_length=20)
    remark: Optional[str] = None
    photo_url: Optional[str] = Field(default=None, max_length=500)
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    updated_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    created_by: Optional[int] = Field(default=None, foreign_key="users.id")
    is_deleted: bool = Field(default=False, nullable=False, index=True)
```

---

## 4. visits 表 — 走访记录

| # | 字段名 | 类型 | 约束 | 默认值 | 说明 |
|---|--------|------|------|--------|------|
| 1 | `id` | INTEGER | PK | — | 主键 |
| 2 | `person_id` | INTEGER | FK → persons.id, NOT NULL, INDEX | — | 关联人员 |
| 3 | `visit_date` | DATE | NOT NULL | — | 走访日期 |
| 4 | `visit_type` | VARCHAR(20) | NOT NULL | — | 走访类型：入户走访/电话走访/集中教育 |
| 5 | `content` | TEXT | NOT NULL | — | 走访内容 |
| 6 | `result` | VARCHAR(200) | — | NULL | 走访结果 |
| 7 | `next_visit_date` | DATE | — | NULL | 下次走访日期 |
| 8 | `visitor_name` | VARCHAR(50) | NOT NULL | — | 走访人姓名 |
| 9 | `created_at` | DATETIME | NOT NULL | CURRENT_TIMESTAMP | 创建时间 |
| 10 | `created_by` | INTEGER | FK → users.id | NULL | 创建人 |

---

## 5. edit_logs 表 — 修改留痕

| # | 字段名 | 类型 | 约束 | 默认值 | 说明 |
|---|--------|------|------|--------|------|
| 1 | `id` | INTEGER | PK | — | 主键 |
| 2 | `entity_type` | VARCHAR(20) | NOT NULL | — | 实体类型：person/visit/file |
| 3 | `entity_id` | INTEGER | NOT NULL, INDEX | — | 实体 ID |
| 4 | `action` | VARCHAR(10) | NOT NULL | — | 操作：create/update/delete |
| 5 | `field_name` | VARCHAR(50) | — | NULL | 修改字段名 |
| 6 | `old_value` | TEXT | — | NULL | 旧值 |
| 7 | `new_value` | TEXT | — | NULL | 新值 |
| 8 | `operator_id` | INTEGER | FK → users.id, NOT NULL | — | 操作人 |
| 9 | `operator_name` | VARCHAR(50) | NOT NULL | — | 操作人姓名（冗余） |
| 10 | `created_at` | DATETIME | NOT NULL | CURRENT_TIMESTAMP | 操作时间 |
| 11 | `ip_address` | VARCHAR(45) | — | NULL | 操作 IP |

---

## 6. users 表 — 系统用户

| # | 字段名 | 类型 | 约束 | 默认值 | 说明 |
|---|--------|------|------|--------|------|
| 1 | `id` | INTEGER | PK | — | 主键 |
| 2 | `username` | VARCHAR(50) | UNIQUE, NOT NULL | — | 用户名 |
| 3 | `hashed_password` | VARCHAR(200) | NOT NULL | — | bcrypt 哈希密码 |
| 4 | `real_name` | VARCHAR(50) | NOT NULL | — | 真实姓名 |
| 5 | `role` | VARCHAR(20) | NOT NULL | "staff" | 角色：staff/vice_director/director |
| 6 | `is_active` | BOOLEAN | NOT NULL | TRUE | 是否启用 |
| 7 | `is_superuser` | BOOLEAN | NOT NULL | FALSE | 是否超级管理员 |
| 8 | `created_at` | DATETIME | NOT NULL | CURRENT_TIMESTAMP | 创建时间 |
| 9 | `last_login_at` | DATETIME | — | NULL | 最后登录时间 |

---

## 7. files 表 — 附件/扫描件

| # | 字段名 | 类型 | 约束 | 默认值 | 说明 |
|---|--------|------|------|--------|------|
| 1 | `id` | INTEGER | PK | — | 主键 |
| 2 | `person_id` | INTEGER | FK → persons.id, NOT NULL, INDEX | — | 关联人员 |
| 3 | `file_name` | VARCHAR(200) | NOT NULL | — | 原始文件名 |
| 4 | `file_path` | VARCHAR(500) | NOT NULL | — | 存储路径 |
| 5 | `file_size` | INTEGER | NOT NULL | — | 文件大小（字节） |
| 6 | `file_type` | VARCHAR(50) | — | NULL | MIME 类型 |
| 7 | `category` | VARCHAR(20) | — | NULL | 文件分类：身份证/释放证明/判决书/其他 |
| 8 | `ocr_text` | TEXT | — | NULL | OCR 识别文本（Spiral 2） |
| 9 | `uploaded_by` | INTEGER | FK → users.id | NULL | 上传人 |
| 10 | `created_at` | DATETIME | NOT NULL | CURRENT_TIMESTAMP | 上传时间 |
| 11 | `is_deleted` | BOOLEAN | NOT NULL | FALSE | 软删除标记 |

---

## 8. 索引设计

```sql
-- persons 表
CREATE INDEX idx_persons_id_number ON persons(id_number);
CREATE INDEX idx_persons_is_deleted ON persons(is_deleted);
CREATE INDEX idx_persons_category ON persons(category);
CREATE INDEX idx_persons_risk_level ON persons(risk_level);
CREATE INDEX idx_persons_help_status ON persons(help_status);
CREATE INDEX idx_persons_name ON persons(name);

-- visits 表
CREATE INDEX idx_visits_person_id ON visits(person_id);
CREATE INDEX idx_visits_visit_date ON visits(visit_date);

-- edit_logs 表
CREATE INDEX idx_edit_logs_entity ON edit_logs(entity_type, entity_id);
CREATE INDEX idx_edit_logs_operator_id ON edit_logs(operator_id);

-- files 表
CREATE INDEX idx_files_person_id ON files(person_id);
```

---

## 9. 枚举值定义

| 字段 | 允许值 |
|------|--------|
| `gender` | 男, 女 |
| `category` | 刑满释放, 解除矫正, 解除强制隔离戒毒 |
| `risk_level` | 高, 中, 低 |
| `help_status` | 在管, 已解管, 脱管 |
| `employment_status` | 就业, 无业, 务农, 退休 |
| `education_level` | 小学, 初中, 高中, 大专, 本科, 研究生 |
| `marital_status` | 未婚, 已婚, 离异, 丧偶 |
| `visit_type` | 入户走访, 电话走访, 集中教育 |
| `action` | create, update, delete |
| `role` | staff, vice_director, director |

---

## 10. 验收标准

1. **AC-1**: 所有 5 张表在 SQLite 中正确创建，字段类型和约束符合规格
2. **AC-2**: 外键关系正确建立（persons ↔ visits, persons ↔ files, users ↔ edit_logs）
3. **AC-3**: 索引创建成功，`EXPLAIN QUERY PLAN` 验证走索引
4. **AC-4**: `id_number` 唯一约束生效，重复插入抛出 `IntegrityError`
5. **AC-5**: 软删除字段 `is_deleted` 默认 FALSE，查询默认过滤
6. **AC-6**: `created_at` 和 `updated_at` 自动填充

---

## 11. 测试用例清单

| 编号 | 测试用例 | 类型 | 预期结果 |
|------|---------|------|---------|
| T-101 | 创建 person 记录 | 单元 | 所有必填字段校验通过 |
| T-102 | id_number 唯一性 | 集成 | 重复插入 → IntegrityError |
| T-103 | 外键完整性 | 集成 | 引用不存在的 user_id → 外键约束失败 |
| T-104 | 默认值验证 | 单元 | is_deleted=False, risk_level="低" |
| T-105 | 枚举值校验 | 单元 | gender="其他" → 校验失败 |
| T-106 | 级联查询 | 集成 | 查询 person 的 visits 列表 |
| T-107 | 软删除查询 | 集成 | 过滤 is_deleted=True 的记录 |
| T-108 | 时间戳自动填充 | 单元 | created_at/updated_at 非空 |
| T-109 | 索引命中 | 集成 | EXPLAIN 验证 id_number 查询走索引 |
| T-110 | edit_logs 记录 | 集成 | 修改 person 后写入 edit_log |
