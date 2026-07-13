from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    balldontlie_api_key: str = ""
    # BALLDONTLIE serves each league from its own subdomain (nba.balldontlie.io,
    # mlb.balldontlie.io, nhl.balldontlie.io, nfl.balldontlie.io). VERIFY this
    # against https://docs.balldontlie.io/ during the Phase 0 spike before
    # relying on it -- see docs/DATA_SOURCE.md.
    balldontlie_base_url_template: str = "https://{league}.balldontlie.io"
    balldontlie_requests_per_minute: int = 60

    database_url: str = "sqlite:///./propcast.db"

    # Weight given to the last-5-games average vs season average in the
    # prediction blend (see docs/ALGORITHM.md).
    recent_form_alpha: float = 0.60

    # Minimum games played this season before a prediction is served at
    # anything above LOW confidence.
    min_games_for_confidence: int = 5

    admin_token: str = ""

    cors_allow_origins: list[str] = ["*"]


@lru_cache
def get_settings() -> Settings:
    return Settings()
