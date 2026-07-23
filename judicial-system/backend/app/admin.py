"""SQLAdmin 管理后台配置"""
from sqladmin import Admin, ModelView
from sqladmin.authentication import AuthenticationBackend
from starlette.requests import Request
from sqlmodel import Session, select

from app.models import User, Person, Visit, EditLog, File
from app.core.security import verify_password, decode_token
from app.core.database import engine as default_engine

# 模块级引擎引用，测试时可覆盖
_engine = default_engine


def _get_engine():
    """动态获取当前引擎（允许测试覆盖）"""
    return _engine


def _set_engine(e):
    """设置引擎（测试用）"""
    global _engine
    _engine = e


class AdminAuth(AuthenticationBackend):
    """SQLAdmin 认证后端 — 复用 JWT 验证逻辑"""

    async def login(self, request: Request) -> bool:
        """处理登录表单"""
        form = await request.form()
        username = form.get("username", "")
        password = form.get("password", "")

        with Session(_get_engine()) as session:
            user = session.exec(
                select(User).where(User.username == username)
            ).first()

            if not user or not verify_password(password, user.hashed_password):
                return False
            if not user.is_active:
                return False
            if user.role != "director":
                return False

            request.session.update({
                "user_id": user.id,
                "username": user.username,
                "role": user.role,
            })
            return True

    async def logout(self, request: Request) -> bool:
        """清除 session"""
        request.session.clear()
        return True

    async def authenticate(self, request: Request) -> bool:
        """验证每次请求的认证状态"""
        user_id = request.session.get("user_id")
        role = request.session.get("role")
        if user_id and role == "director":
            return True

        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Bearer "):
            token = auth_header[7:]
            payload = decode_token(token)
            if payload and payload.get("type") == "access":
                username = payload.get("sub")
                if username:
                    with Session(_get_engine()) as session:
                        user = session.exec(
                            select(User).where(User.username == username)
                        ).first()
                        if user and user.is_active and user.role == "director":
                            request.session.update({
                                "user_id": user.id,
                                "username": user.username,
                                "role": user.role,
                            })
                            return True

        return False


# ========== ModelView 定义 ==========

class UserAdmin(ModelView, model=User):
    """用户管理"""
    name = "用户"
    name_plural = "用户管理"
    icon = "fa-solid fa-users"

    column_list = [User.username, User.real_name, User.role, User.is_active, User.created_at]
    column_searchable_list = [User.username, User.real_name]
    column_sortable_list = [User.username, User.role, User.created_at]
    column_default_sort = [(User.created_at, True)]

    form_choices = {
        "role": [
            ("clerk", "内勤"),
            ("deputy", "副所长"),
            ("director", "所长"),
        ]
    }

    column_labels = {
        User.username: "用户名",
        User.real_name: "真实姓名",
        User.role: "角色",
        User.is_active: "是否启用",
        User.created_at: "创建时间",
    }


class PersonAdmin(ModelView, model=Person):
    """安置帮教人员管理"""
    name = "人员"
    name_plural = "人员管理"
    icon = "fa-solid fa-id-card"

    column_list = [
        Person.name, Person.id_card, Person.gender, Person.status,
        Person.risk_level, Person.responsible_person, Person.edu_end_date,
    ]
    column_searchable_list = [Person.name, Person.id_card, Person.phone]
    column_sortable_list = [Person.name, Person.status, Person.risk_level, Person.created_at]
    column_default_sort = [(Person.created_at, True)]

    column_labels = {
        Person.name: "姓名",
        Person.id_card: "身份证号",
        Person.gender: "性别",
        Person.status: "状态",
        Person.risk_level: "风险等级",
        Person.responsible_person: "帮教责任人",
        Person.edu_end_date: "帮教截止日期",
    }

    column_formatters = {
        Person.status: lambda m, a: m.status,
        Person.risk_level: lambda m, a: m.risk_level,
    }


class VisitAdmin(ModelView, model=Visit):
    """走访记录管理"""
    name = "走访记录"
    name_plural = "走访记录"
    icon = "fa-solid fa-clipboard-list"

    column_list = [
        Visit.person_id, Visit.visit_date, Visit.visitor,
        Visit.visit_method, Visit.has_abnormal,
    ]
    column_searchable_list = [Visit.visitor, Visit.content]
    column_sortable_list = [Visit.visit_date, Visit.visitor, Visit.has_abnormal]
    column_default_sort = [(Visit.visit_date, True)]

    column_labels = {
        Visit.person_id: "人员ID",
        Visit.visit_date: "走访日期",
        Visit.visitor: "走访人",
        Visit.visit_method: "走访方式",
        Visit.has_abnormal: "有无异常",
    }


class EditLogAdmin(ModelView, model=EditLog):
    """修改留痕（只读）"""
    name = "修改记录"
    name_plural = "修改留痕"
    icon = "fa-solid fa-history"

    can_create = False
    can_edit = False
    can_delete = False

    column_list = [
        EditLog.table_name, EditLog.record_id, EditLog.field_name,
        EditLog.old_value, EditLog.new_value, EditLog.editor, EditLog.edited_at,
    ]
    column_sortable_list = [EditLog.edited_at, EditLog.table_name, EditLog.editor]
    column_default_sort = [(EditLog.edited_at, True)]

    column_labels = {
        EditLog.table_name: "表名",
        EditLog.record_id: "记录ID",
        EditLog.field_name: "字段名",
        EditLog.old_value: "原值",
        EditLog.new_value: "新值",
        EditLog.editor: "修改人",
        EditLog.edited_at: "修改时间",
    }


class FileAdmin(ModelView, model=File):
    """附件管理（只读）"""
    name = "附件"
    name_plural = "附件管理"
    icon = "fa-solid fa-file"

    can_create = False
    can_edit = False
    can_delete = False

    column_list = [
        File.person_id, File.file_type, File.original_name, File.uploaded_at,
    ]
    column_sortable_list = [File.uploaded_at, File.file_type]
    column_default_sort = [(File.uploaded_at, True)]

    column_labels = {
        File.person_id: "人员ID",
        File.file_type: "文件类型",
        File.original_name: "原始文件名",
        File.uploaded_at: "上传时间",
    }


def setup_admin(app, db_engine=None):
    """初始化 SQLAdmin 并注册到 FastAPI 应用"""
    if db_engine:
        _set_engine(db_engine)

    authentication_backend = AdminAuth(secret_key="admin-secret-key")

    admin = Admin(
        app=app,
        engine=_get_engine(),
        title="安置帮教管理后台",
        logo_url=None,
        authentication_backend=authentication_backend,
    )

    admin.add_view(UserAdmin)
    admin.add_view(PersonAdmin)
    admin.add_view(VisitAdmin)
    admin.add_view(EditLogAdmin)
    admin.add_view(FileAdmin)

    return admin
