from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    youtube_api_key: str
    database_url: str = "sqlite+aiosqlite:///./data/workflows.db"
    log_level: str = "INFO"
    
    class Config:
        env_file = ".env"

@lru_cache()
def get_settings():
    return Settings()