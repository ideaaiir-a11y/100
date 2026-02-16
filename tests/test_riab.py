import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.core.database import Base, get_db
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from app.services.riab_auth import riab_auth
import asyncio
import os

# Setup async SQLite for testing
DB_PATH = "./test_riab.db"
SQLALCHEMY_DATABASE_URL = f"sqlite+aiosqlite:///{DB_PATH}"
engine = create_async_engine(SQLALCHEMY_DATABASE_URL)
AsyncTestingSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def override_get_db():
    async with AsyncTestingSessionLocal() as session:
        yield session

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

@pytest.fixture(autouse=True, scope="function")
def setup_db():
    from sqlalchemy import create_engine
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    sync_engine = create_engine(f"sqlite:///{DB_PATH}")
    Base.metadata.create_all(bind=sync_engine)
    yield
    # Base.metadata.drop_all(bind=sync_engine)
    # os.remove(DB_PATH)

def test_riab_auth_logic():
    token = riab_auth.generate_token("user123")
    assert riab_auth.verify_token(token) is True
    assert riab_auth.verify_token("invalid_token") is False

def test_riab_endpoints_unauth():
    resp = client.get("/api/v1/riab/token")
    assert resp.status_code == 401

def test_riab_status_endpoint():
    resp = client.get("/api/v1/riab/status?network_load=0.8")
    assert resp.status_code == 200
    data = resp.json()
    assert "status" in data

def test_riab_verify_identity():
    resp = client.post("/api/v1/riab/verify-identity?proof=zkp_proof_123")
    assert resp.status_code == 200

    resp = client.post("/api/v1/riab/verify-identity?proof=invalid")
    assert resp.status_code == 400

def test_riab_full_flow():
    # 1. Register
    reg = client.post("/api/v1/auth/register", json={"email": "bridge@example.com", "username": "bridge_user", "password": "password123"})
    assert reg.status_code == 200

    # 2. Login
    log_resp = client.post("/api/v1/auth/login", data={"username": "bridge_user", "password": "password123"})
    assert log_resp.status_code == 200
    access_token = log_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}

    # 3. Get RIAB token
    riab_resp = client.get("/api/v1/riab/token", headers=headers)
    assert riab_resp.status_code == 200
    riab_token = riab_resp.json()["riab_token"]

    # 4. Verify
    assert riab_auth.verify_token(riab_token) is True
