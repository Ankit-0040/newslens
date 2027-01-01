"""App settings, read from environment variables (and backend/.env in development)."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "NewsLens API"
    environment: str = "development"

    # Comma-separated list of frontend origins allowed to call the API.
    cors_origins: str = "http://localhost:5173"

    # Filled in during later phases.
    database_url: str = ""        # Neon Postgres (Phase 1)
    redis_url: str = ""           # Upstash Redis (Phase 7)
    gemini_api_key: str = ""      # Google AI Studio (Phase 5)
    google_client_id: str = ""    # Google OAuth (Phase 4)
    jwt_secret: str = "change-me"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
