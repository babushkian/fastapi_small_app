from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path
from pydantic import computed_field, Field
from datetime import timedelta


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")
    DATABASE_NAME: str
    BASE_DIR: Path = Path(__file__).resolve().parents[1]
    PASSWORD_LIFETIME_HOURS: float = Field(default=90 * 24, exclude=True)
    SESSION_LIFETIME_HOURS: float = Field(default=14 * 24, exclude=True)

    @computed_field
    @property
    def password_lifetime(self) -> timedelta:
        return timedelta(hours=self.PASSWORD_LIFETIME_HOURS)

    @computed_field
    @property
    def session_lifetime(self) -> timedelta:
        return timedelta(hours=self.SESSION_LIFETIME_HOURS)

    @computed_field
    @property
    def pre_auth_session_lifetime(self) -> timedelta:
        return timedelta(minutes=5)

    @computed_field
    @property
    def database_url(self) -> str:
        return f"sqlite+aiosqlite:///{str(self.BASE_DIR / self.DATABASE_NAME)}"

    @computed_field
    @property
    def sync_database_url(self) -> str:
        """Строка для миграций alembic, которые проходят в синхронном режиме, без асинхронного драйвера"""
        return f"sqlite:///{str(self.BASE_DIR / self.DATABASE_NAME)}"


settings = Settings()
