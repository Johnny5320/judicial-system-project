"""SQLAdmin 管理后台测试"""
import pytest
from fastapi.testclient import TestClient
from sqlmodel import SQLModel, Session, create_engine
from sqlmodel.pool import StaticPool

from app.main import app
from app.core.database import get_session
from app.models import User
from app.core.security import hash_password
import app.admin as admin_mod


@pytest.fixture
def client():
    """测试客户端 — 使用内存数据库"""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)

    # 让 admin 模块使用同一个测试引擎
    admin_mod._set_engine(engine)

    with Session(engine) as session:
        # 创建 director 用户
        director = User(
            username="director1",
            hashed_password=hash_password("pass123"),
            real_name="所长一号",
            role="director",
            is_active=True,
        )
        # 创建 clerk 用户
        clerk = User(
            username="clerk1",
            hashed_password=hash_password("pass123"),
            real_name="内勤一号",
            role="clerk",
            is_active=True,
        )
        session.add(director)
        session.add(clerk)
        session.commit()

    def get_test_session():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_session] = get_test_session
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def _login(client, username="director1", password="pass123"):
    """辅助方法：通过 SQLAdmin 登录页面登录"""
    resp = client.post(
        "/admin/login",
        data={"username": username, "password": password},
        follow_redirects=False,
    )
    return resp


def test_admin_unauthenticated_redirect(client):
    """未登录访问 /admin 应被重定向到登录页"""
    resp = client.get("/admin/", follow_redirects=False)
    assert resp.status_code in (302, 307, 401)


def test_admin_director_can_login(client):
    """director 角色可以登录管理后台"""
    resp = _login(client, "director1", "pass123")
    assert resp.status_code in (200, 302, 307)


def test_admin_director_can_access(client):
    """director 角色可以访问管理后台"""
    _login(client, "director1", "pass123")
    resp = client.get("/admin/")
    assert resp.status_code == 200


def test_admin_clerk_rejected(client):
    """clerk 角色无法登录管理后台"""
    resp = _login(client, "clerk1", "pass123")
    # 登录尝试返回（可能是重定向回登录页或 400）
    # 然后尝试访问 admin，应该被拒绝
    resp2 = client.get("/admin/", follow_redirects=False)
    assert resp2.status_code in (302, 307, 401)


def test_admin_wrong_password(client):
    """错误密码无法登录"""
    resp = _login(client, "director1", "wrongpassword")
    # 登录失败，返回登录页（可能 200 或重定向）
    # 尝试访问 admin，应该被拒绝
    resp2 = client.get("/admin/", follow_redirects=False)
    assert resp2.status_code in (302, 307, 401)


def test_admin_models_registered(client):
    """登录后能访问各模型列表页"""
    _login(client, "director1", "pass123")

    for path in [
        "/admin/user/list",
        "/admin/person/list",
        "/admin/visit/list",
        "/admin/editlog/list",
        "/admin/file/list",
    ]:
        resp = client.get(path)
        assert resp.status_code == 200, f"访问 {path} 失败: {resp.status_code}"
