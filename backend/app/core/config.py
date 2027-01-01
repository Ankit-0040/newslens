"""App settings, read from environment variables (and backend/.env in development)."""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]
REPO_ROOT = BACKEND_DIR.parent

# Later files win. Root .env.local is written by `neon init` / `neon env pull`
# (DATABASE_URL etc.); backend/.env holds the app's own secrets. Real
# environment variables (e.g. on Vercel) override both.
ENV_FILES = (REPO_ROOT / ".env.local", BACKEND_DIR / ".env")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ENV_FILES, env_file_encoding="utf-8", extra="ignore")

    app_name: str = "NewsLens API"
    environment: str = "development"

    # Comma-separated list of frontend origins allowed to call the API.
    cors_origins: str = "http://localhost:5173"

    # Filled in during later phases.
    database_url: str = ""        # Neon pooled URL, from root .env.local
    database_url_unpooled: str = ""  # Neon direct URL, for migrations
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
