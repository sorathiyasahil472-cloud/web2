import os
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from app.core.config import get_settings
from app.core.database import Base, get_db
from app.core.security import hash_password
from app.core.seed import seed_database
from app.main import app
from app.models.role import Role
from app.models.user import User

settings = get_settings()
TEST_DB_URL = os.getenv("TEST_DATABASE_URL") or settings.TEST_DATABASE_URL

engine = create_engine(TEST_DB_URL, pool_pre_ping=True)
TestingSessionLocal = sessionmaker(
    bind=engine, autocommit=False, autoflush=False, expire_on_commit=False
)


@pytest.fixture(scope="session", autouse=True)
def setup_test_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    with TestingSessionLocal() as db:
        seed_database(db)
        for role_name, email in [
            ("Admin", "admin@pulse.test"),
            ("Editor", "editor@pulse.test"),
            ("Journalist", "journalist@pulse.test"),
            ("Content Manager", "content@pulse.test"),
        ]:
            if not db.scalar(select(User).where(User.email == email)):
                role = db.scalar(select(Role).where(Role.role_name == role_name))
                db.add(
                    User(
                        full_name=f"Test {role_name}",
                        email=email,
                        password_hash=hash_password("PulsePass123!"),
                        city="Ahmedabad",
                        role_id=role.id,
                    )
                )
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
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def _login(client, email, password="PulsePass123!"):
    resp = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert resp.status_code == 200
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


@pytest.fixture()
def reader_headers(client):
    reg = client.post(
        "/api/v1/auth/register",
        json={
            "name": "Reader One",
            "email": "reader1@pulse.test",
            "password": "ReaderPassword1!",
            "city": "Ahmedabad",
        },
    )
    if reg.status_code == 201:
        return {"Authorization": f"Bearer {reg.json()['access_token']}"}
    return _login(client, "reader1@pulse.test", "ReaderPassword1!")


@pytest.fixture()
def admin_headers(client):
    return _login(client, "admin@pulse.test")


@pytest.fixture()
def editor_headers(client):
    return _login(client, "editor@pulse.test")


@pytest.fixture()
def journalist_headers(client):
    return _login(client, "journalist@pulse.test")


@pytest.fixture()
def content_headers(client):
    return _login(client, "content@pulse.test")
