from functools import lru_cache
import os

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

DEFAULT_LOCAL_SQLITE_URL = "sqlite:///./training_module.db"
VERCEL_TMP_SQLITE_URL = "sqlite:////tmp/training_module.db"


class Settings(BaseSettings):
    app_name: str = "Training Module API"
    debug: bool = False
    database_url: str = DEFAULT_LOCAL_SQLITE_URL

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @model_validator(mode="after")
    def use_writable_sqlite_on_vercel(self) -> "Settings":
        # Vercel deployments run on a read-only filesystem except /tmp.
        if os.getenv("VERCEL") and self.database_url == DEFAULT_LOCAL_SQLITE_URL:
            self.database_url = VERCEL_TMP_SQLITE_URL
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
