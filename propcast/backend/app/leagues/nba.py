from app.leagues.base import LeagueAdapter, StatDef


def _parse_minutes(min_str: str | None) -> float:
    """BALLDONTLIE returns NBA minutes as 'MM:SS' or 'MM'."""
    if not min_str:
        return 0.0
    if ":" in min_str:
        minutes, _, seconds = min_str.partition(":")
        try:
            return int(minutes) + int(seconds) / 60.0
        except ValueError:
            return 0.0
    try:
        return float(min_str)
    except ValueError:
        return 0.0


class NBAAdapter(LeagueAdapter):
    league_code = "nba"

    _STAT_DEFS = [
        StatDef("pts", "Points", "scoring", "normal", stat_floor=2.5),
        StatDef("reb", "Rebounds", "rebounding", "normal", stat_floor=1.5),
        StatDef("ast", "Assists", "playmaking", "normal", stat_floor=1.5),
        StatDef("stl", "Steals", "defense", "poisson", stat_floor=0.5),
        StatDef("blk", "Blocks", "defense", "poisson", stat_floor=0.5),
        StatDef("fg3m", "3-Pointers Made", "scoring", "poisson", stat_floor=0.75),
        StatDef("turnover", "Turnovers", "playmaking", "normal", stat_floor=0.75),
        StatDef("pts_reb_ast", "Pts + Reb + Ast", "combo", "normal", stat_floor=3.0),
    ]

    @property
    def stat_defs(self) -> list[StatDef]:
        return self._STAT_DEFS

    def extract_stats(self, raw_stat_row: dict) -> dict[str, float]:
        pts = float(raw_stat_row.get("pts") or 0)
        reb = float(raw_stat_row.get("reb") or 0)
        ast = float(raw_stat_row.get("ast") or 0)
        return {
            "pts": pts,
            "reb": reb,
            "ast": ast,
            "stl": float(raw_stat_row.get("stl") or 0),
            "blk": float(raw_stat_row.get("blk") or 0),
            "fg3m": float(raw_stat_row.get("fg3m") or 0),
            "turnover": float(raw_stat_row.get("turnover") or 0),
            "pts_reb_ast": pts + reb + ast,
        }

    def extract_minutes(self, raw_stat_row: dict) -> float:
        return _parse_minutes(raw_stat_row.get("min"))
