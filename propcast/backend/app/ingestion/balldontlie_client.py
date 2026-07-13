"""Thin, rate-limited client for the BALLDONTLIE API.

Docs: https://docs.balldontlie.io/
Note: which paid tier (ALL-STAR vs GOAT) is required to fetch per-game player
stats (needed for "last 5 games") is unverified against the live API as of
writing this — see docs/DATA_SOURCE.md. Spike-test this before relying on it.
"""

from __future__ import annotations

import time
from collections.abc import Iterator

import httpx

from app.core.config import get_settings


class BallDontLieError(RuntimeError):
    pass


class RateLimiter:
    """Simple fixed-window limiter: sleeps as needed to stay under N requests/minute."""

    def __init__(self, requests_per_minute: int) -> None:
        self._min_interval = 60.0 / max(requests_per_minute, 1)
        self._last_call: float = 0.0

    def wait(self) -> None:
        elapsed = time.monotonic() - self._last_call
        remaining = self._min_interval - elapsed
        if remaining > 0:
            time.sleep(remaining)
        self._last_call = time.monotonic()


class BallDontLieClient:
    def __init__(
        self,
        league: str,
        api_key: str | None = None,
        base_url: str | None = None,
        requests_per_minute: int | None = None,
    ):
        settings = get_settings()
        self.league = league
        self.api_key = api_key if api_key is not None else settings.balldontlie_api_key
        self.base_url = (base_url or settings.balldontlie_base_url_template.format(league=league)).rstrip("/")
        self._limiter = RateLimiter(requests_per_minute or settings.balldontlie_requests_per_minute)
        self._client = httpx.Client(timeout=30.0)

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> "BallDontLieClient":
        return self

    def __exit__(self, *exc) -> None:
        self.close()

    def _headers(self) -> dict[str, str]:
        if not self.api_key:
            raise BallDontLieError(
                "BALLDONTLIE_API_KEY is not set. Sign up at balldontlie.io and set it as an env var."
            )
        return {"Authorization": self.api_key}

    def get(self, path: str, params: dict | None = None, max_retries: int = 5) -> dict:
        url = f"{self.base_url}{path}"
        attempt = 0
        while True:
            self._limiter.wait()
            response = self._client.get(url, params=params or {}, headers=self._headers())
            if response.status_code == 429 and attempt < max_retries:
                backoff = min(2**attempt, 30)
                time.sleep(backoff)
                attempt += 1
                continue
            if response.status_code >= 500 and attempt < max_retries:
                backoff = min(2**attempt, 30)
                time.sleep(backoff)
                attempt += 1
                continue
            if response.status_code >= 400:
                raise BallDontLieError(
                    f"BALLDONTLIE request failed: {response.status_code} {response.text[:300]}"
                )
            return response.json()

    def paginate(self, path: str, params: dict | None = None, per_page: int = 100) -> Iterator[dict]:
        """Yields individual result rows, following the API's cursor pagination."""
        cursor: int | None = None
        base_params = dict(params or {})
        base_params["per_page"] = per_page
        while True:
            request_params = dict(base_params)
            if cursor is not None:
                request_params["cursor"] = cursor
            payload = self.get(path, request_params)
            yield from payload.get("data", [])
            cursor = payload.get("meta", {}).get("next_cursor")
            if not cursor:
                break

    def get_teams(self) -> Iterator[dict]:
        yield from self.paginate("/v1/teams")

    def get_active_players(self) -> Iterator[dict]:
        yield from self.paginate("/v1/players/active")

    def get_season_game_logs(self, player_id: str, season: int) -> Iterator[dict]:
        yield from self.paginate(
            "/v1/stats",
            params={"player_ids[]": player_id, "seasons[]": season},
        )
