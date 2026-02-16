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
import os
import time

# Setup async SQLite for testing
DB_PATH_BASIC = "./test_api_basic.db"
SQLALCHEMY_DATABASE_URL = f"sqlite+aiosqlite:///{DB_PATH_BASIC}"
engine = create_async_engine(SQLALCHEMY_DATABASE_URL)
AsyncTestingSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def override_get_db():
    async with AsyncTestingSessionLocal() as session:
        yield session

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c

@pytest.fixture(autouse=True, scope="function")
def setup_db():
    from sqlalchemy import create_engine
    if os.path.exists(DB_PATH_BASIC):
        try:
            os.remove(DB_PATH_BASIC)
        except PermissionError:
            pass
    sync_engine = create_engine(f"sqlite:///{DB_PATH_BASIC}")
    Base.metadata.create_all(bind=sync_engine)
    sync_engine.dispose()
    yield

@pytest.mark.asyncio
async def test_classify_interaction():
    assert await classify_interaction("short") == "consumptive"

@pytest.mark.asyncio
async def test_calculate_value():
    res = await calculate_value("text", "resp", "creative")
    assert res["net_value"] > 0

def test_root(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "CREAI" in response.json()["message"]

def test_full_flow(client):
    reg_resp = client.post("/api/v1/auth/register", json={"email": "jules@example.com", "username": "jules", "password": "securepassword"})
    assert reg_resp.status_code == 200

    log_resp = client.post("/api/v1/auth/login", data={"username": "jules", "password": "securepassword"})
    assert log_resp.status_code == 200
    token = log_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    i_resp = client.post("/api/v1/interactions/", json={"input_text": "A very long creative input " * 10}, headers=headers)
    assert i_resp.status_code == 200
    i_data = i_resp.json()
    assert i_data["level"] == "creative"
    i_id = i_data["id"]

    m_resp = client.post("/api/v1/masterpieces/", json={"interaction_id": i_id, "title": "My Creative Masterpiece"}, headers=headers)
    assert m_resp.status_code == 200
    assert m_resp.json()["title"] == "My Creative Masterpiece"

def test_unauthenticated_interaction(client):
    resp = client.post("/api/v1/interactions/", json={"input_text": "test"})
    assert resp.status_code == 401
