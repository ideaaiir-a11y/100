import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.services.classifier import classify_interaction
from app.services.valuation import calculate_value
from app.models.models import User, Interaction
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from app.core.database import Base, get_db
import uuid
import asyncio

# Setup async SQLite for testing
SQLALCHEMY_DATABASE_URL = "sqlite+aiosqlite:///./test_api.db"
engine = create_async_engine(SQLALCHEMY_DATABASE_URL)
AsyncTestingSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def override_get_db():
    async with AsyncTestingSessionLocal() as session:
        yield session

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

@pytest.fixture(autouse=True, scope="module")
def setup_db():
    from sqlalchemy import create_engine
    sync_engine = create_engine("sqlite:///./test_api.db")
    Base.metadata.create_all(bind=sync_engine)
    yield
    Base.metadata.drop_all(bind=sync_engine)

@pytest.mark.asyncio
async def test_classify_interaction():
    assert await classify_interaction("short") == "consumptive"

@pytest.mark.asyncio
async def test_calculate_value():
    res = await calculate_value("text", "resp", "creative")
    assert res["net_value"] > 0

def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert "CREAI" in response.json()["message"]

def test_full_flow():
    # 1. Register
    reg_resp = client.post("/api/v1/auth/register", json={"email": "jules@example.com", "username": "jules", "password": "securepassword"})
    assert reg_resp.status_code == 200

    # 2. Login
    log_resp = client.post("/api/v1/auth/login", data={"username": "jules", "password": "securepassword"})
    assert log_resp.status_code == 200
    token = log_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 3. Create Interaction (Authenticated)
    i_resp = client.post("/api/v1/interactions/", json={"input_text": "A very long creative input " * 10}, headers=headers)
    assert i_resp.status_code == 200
    i_data = i_resp.json()
    assert i_data["level"] == "creative"
    i_id = i_data["id"]

    # 4. Create Masterpiece
    m_resp = client.post("/api/v1/masterpieces/", json={"interaction_id": i_id, "title": "My Creative Masterpiece"}, headers=headers)
    assert m_resp.status_code == 200
    assert m_resp.json()["title"] == "My Creative Masterpiece"

def test_unauthenticated_interaction():
    resp = client.post("/api/v1/interactions/", json={"input_text": "test"})
    assert resp.status_code == 401 # Should fail
