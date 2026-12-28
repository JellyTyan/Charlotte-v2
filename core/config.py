"""Global Bot Configuration"""
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

class Config(BaseSettings):
    DATABASE_URL: str
    REDIS_URL: str
    ADMIN_ID: int
    DUMP_CHANNEL_ID: int
    TELEGRAM_API_ID: str
    TELEGRAM_API_HASH: str
    TELEGRAM_LOCAL: bool
    TELEGRAM_SERVER_URL: str
    LOSSLESS_CORE_URL: str
    MEDIA_CORE_URL: str
    UPDATE_MAX_AGE_SECONDS: int = Field(default=60, gt=0)
    DOWNLOAD_MAX_ACTIVE: int = Field(default=10, gt=0)
    DOWNLOAD_MAX_PENDING: int = Field(default=200, ge=0)
    # One link downloads at a time per user, the others wait; this is both together.
    DOWNLOAD_MAX_PER_USER: int = Field(default=10, gt=0)
    METRICS_ENABLED: bool = False
    METRICS_PORT: int = Field(default=9108, gt=0, le=65535)
    MUSIC_REFRESH: bool = False  # tasks/music_refresh.py: slowly check cached tracks and add lossless copies

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @classmethod
    def instance(cls) -> "Config":
        return settings


settings = Config()