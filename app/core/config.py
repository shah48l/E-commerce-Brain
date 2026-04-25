from pydantic_settings import BaseSettings
from functools import lru_cache
from pydantic import ConfigDict



class Settings(BaseSettings):
    # Database
    DATABASE_URL: str

    # Redis
    REDIS_URL: str = "redis://localhost:6379"

    # EPAM DIAL
    DIAL_API_KEY: str
    DIAL_BASE_URL: str = "https://ai-proxy.lab.epam.com"
    DIAL_API_VERSION: str = "2024-02-01"
    DIAL_MODEL: str = "gpt-4o-mini-2024-07-18"

    # LangSmith
    LANGCHAIN_API_KEY: str = ""
    LANGCHAIN_TRACING_V2: str = "true"
    LANGCHAIN_PROJECT: str = "ecommerce-brain"

    # App
    APP_ENV: str = "development"
    DEBUG: bool = True

    # New (Pydantic V2)
    model_config = ConfigDict(
    env_file=".env",
    case_sensitive=True
)


@lru_cache()
def get_settings() -> Settings:
    return Settings()