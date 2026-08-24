"""Application configuration"""

from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    APP_NAME: str = "Autonomous B2B Sales Pipeline"
    APP_ENV: str = "development"
    DEBUG: bool = True
    SECRET_KEY: str = "change-this"
    BASE_URL: str = "http://localhost:8000"
    API_V1_PREFIX: str = "/api/v1"
    DATABASE_URL: str = "sqlite:///./b2b_pipeline.db"
    JWT_SECRET_KEY: str = "change-this-jwt"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8000"]
    LOG_LEVEL: str = "INFO"
    RATE_LIMIT_REQUESTS: int = 100
    RATE_LIMIT_WINDOW: int = 60
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
