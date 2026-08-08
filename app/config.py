
"""
Centralized Configuration
Uses pydantic-settings for validated environment variables.
"""

from dotenv import load_dotenv
from pydantic_settings import BaseSettings
from functools import lru_cache

load_dotenv()

class Settings(BaseSettings):
    # LLM Configuration
    groq_api_key: str
    primary_model: str = "openai/gpt-oss-120b"
    fallback_model: str = "openai/gpt-oss-120b"

    # LangSmith
    langchain_tracing_v2: bool = True
    langsmith_api_key: str = ""
    langsmith_project: str = "production-api"

    # Application
    app_env: str = "development"
    log_level: str = "INFO"
    rate_limit: str = "20/minute"
    cache_ttl_seconds: int = 300
    max_retries: int = 3
    
    
    model_config = {"env_file": ".env", "extra": "ignore"}

    @property
    def is_production(self):
        return self.app_env=="production"
    
@lru_cache
def get_settings()->Settings:
    """Cached settings instance - loaded once, reused everywhere."""
    return Settings()