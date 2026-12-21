import os
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from app.core.config import get_settings
from app.core.security import hash_password
from app.database.base import Base
from app.database.connection import get_db
from app.database.seed import seed_database
from app.main import app
from app.models.shopping import Cart, Wishlist
from app.models.user import User, UserRole

settings = get_settings()
TEST_DB_URL = os.getenv("TEST_DATABASE_URL") or settings.TEST_DATABASE_URL

engine = create_engine(TEST_DB_URL, pool_pre_ping=True)
TestingSessionLocal = sessionmaker(
    bind=engine, autocommit=False, autoflush=False, expire_on_commit=False
)


@pytest.fixture(scope="session", autouse=True)
def setup_test_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    with TestingSessionLocal() as db:
        seed_database(db)
        admin_role = db.scalar(select(UserRole).where(UserRole.name == "Admin"))
        if not db.scalar(select(User).where(User.email == "admin@thedripvault.test")):
            admin_user = User(
                role_id=admin_role.id,
                name="Test Admin",
                email="admin@thedripvault.test",
                phone="+1-212-555-0199",
                password_hash=hash_password("AdminPass123!"),
                tier="Vault Executive",
            )
            db.add(admin_user)
            db.flush()
            db.add(Cart(user_id=admin_user.id))
            db.add(Wishlist(user_id=admin_user.id))
            db.commit()
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def db_session():
    with TestingSessionLocal() as db:
        yield db


@pytest.fixture()
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def customer_auth(client):
    email = "shopper@thedripvault.test"
    password = "ShopperPassword123!"
    reg_resp = client.post(
        "/api/v1/auth/register",
        json={
            "name": "Test Shopper",
            "email": email,
            "phone": "+1-212-555-0111",
            "password": password,
        },
    )
    if reg_resp.status_code == 201:
        data = reg_resp.json()
    else:
        login_resp = client.post(
            "/api/v1/auth/login",
            json={"email": email, "password": password},
        )
        data = login_resp.json()
    return {
        "headers": {"Authorization": f"Bearer {data['access_token']}"},
        "refresh_token": data["refresh_token"],
        "user": data["user"],
    }


@pytest.fixture()
def admin_headers(client):
    resp = client.post(
        "/api/v1/auth/login",
        json={
            "email": "admin@thedripvault.test",
            "password": "AdminPass123!",
        },
    )
    assert resp.status_code == 200
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
