from app.leagues.base import LeagueAdapter
from app.leagues.nba import NBAAdapter

LEAGUE_ADAPTERS: dict[str, LeagueAdapter] = {
    "nba": NBAAdapter(),
}


def get_adapter(league: str) -> LeagueAdapter:
    try:
        return LEAGUE_ADAPTERS[league]
    except KeyError as exc:
        raise ValueError(f"Unsupported league: {league!r}") from exc
