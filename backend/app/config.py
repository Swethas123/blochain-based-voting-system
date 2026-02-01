"""
Application configuration.
Uses environment variables with sensible defaults for local development.
"""
from functools import lru_cache

try:
    from pydantic_settings import BaseSettings
except ImportError:
    from pydantic import BaseSettings  # pydantic < 2

class Settings(BaseSettings):
    """App settings - override via env vars in production."""
    APP_NAME: str = "Blockchain Voting System"
    DEBUG: bool = False
    DATABASE_URL: str = "sqlite:///./voting.db"
    SECRET_KEY: str = "change-this-in-production-use-env-var"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:3000"

    class Config:
        env_file = ".env"
        extra = "ignore"

    @property
    def cors_origins_list(self):
        return [x.strip() for x in self.CORS_ORIGINS.split(",") if x.strip()]


@lru_cache()
def get_settings() -> Settings:
    return Settings()
