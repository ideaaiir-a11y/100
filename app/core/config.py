from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    PROJECT_NAME: str = "CREAI: Intelligent Co-creation Platform"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"

    # Database
    POSTGRES_SERVER: str = "localhost"
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "password"
    POSTGRES_DB: str = "creai_db"
    DATABASE_URL: str = f"postgresql+asyncpg://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_SERVER}/{POSTGRES_DB}"

    # JWT
    SECRET_KEY: str = "secret" # Change in production
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # Blockchain
    WEB3_PROVIDER_URI: str = "http://localhost:8545"
    TOKEN_CONTRACT_ADDRESS: Optional[str] = None
    REWARD_CONTRACT_ADDRESS: Optional[str] = None
    ORACLE_ADDRESS: Optional[str] = None
    ORACLE_PRIVATE_KEY: Optional[str] = None

    class Config:
        case_sensitive = True

settings = Settings()
