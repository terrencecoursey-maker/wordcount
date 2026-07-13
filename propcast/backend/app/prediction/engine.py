"""Explainable v1 prediction algorithm.

Blends a player's season average with a heavier-weighted average of their
last 5 games played (minutes_played > 0, i.e. DNPs/inactive games excluded)
to estimate P(stat > line), via a continuity-corrected Normal approximation.

See ../../docs/ALGORITHM.md for the full write-up and rationale, including
why Normal-for-everything is a deliberate MVP simplification (Poisson would
be more honest for low-count stats like blocks/steals) and where a learned
model could later replace this without changing the function signature.
"""

from __future__ import annotations

from dataclasses import dataclass
from statistics import NormalDist, mean, pstdev

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.models import Game, Player, PlayerGameStat
from app.leagues import get_adapter
from app.prediction.schemas import PredictionResult

_NORMAL = NormalDist()


@dataclass(frozen=True)
class StatHistory:
    """Chronologically descending (most recent first) values for one stat,
    restricted to games the player actually played in the current season."""

    values_desc: list[float]

    @property
    def games_played(self) -> int:
        return len(self.values_desc)

    def last(self, n: int) -> list[float]:
        return self.values_desc[:n]


def _confidence_label(prob_over: float, games_played: int, min_games: int) -> str:
    edge = abs(prob_over - 0.5)
    if games_played < min_games:
        return "LOW"
    if edge >= 0.18 and games_played >= 10:
        return "HIGH"
    if edge >= 0.08:
        return "MEDIUM"
    return "LOW"


def compute_prediction(
    stat_key: str,
    line: float,
    history: StatHistory,
    stat_floor: float,
    alpha: float | None = None,
    min_games: int | None = None,
) -> PredictionResult:
    """Pure math core — no DB access — so it can be unit tested and
    independently spot-checked against a hand computation.
    """
    settings = get_settings()
    alpha = settings.recent_form_alpha if alpha is None else alpha
    min_games = settings.min_games_for_confidence if min_games is None else min_games

    season_values = history.values_desc
    last5_values = history.last(5)
    last10_values = history.last(10)

    games_played = history.games_played
    insufficient_sample = games_played == 0

    if insufficient_sample:
        return PredictionResult(
            player_id=0,
            stat_key=stat_key,
            line=line,
            prob_over=0.5,
            prob_under=0.5,
            confidence_label="LOW",
            mu_season=0.0,
            mu_last5=0.0,
            sigma_blend=stat_floor,
            hit_rate_last10=0.0,
            games_played_season=0,
            last5_values=[],
            last10_values=[],
            insufficient_sample=True,
        )

    mu_season = mean(season_values)
    mu_last5 = mean(last5_values) if last5_values else mu_season
    sigma_season = pstdev(season_values) if len(season_values) > 1 else stat_floor
    sigma_recent = pstdev(last10_values) if len(last10_values) > 1 else sigma_season

    mu_blend = alpha * mu_last5 + (1 - alpha) * mu_season
    sigma_blend = (alpha * sigma_recent**2 + (1 - alpha) * sigma_season**2) ** 0.5
    sigma_blend = max(sigma_blend, stat_floor)

    # Continuity correction: the underlying stat is integer-valued but we
    # approximate it with a continuous Normal distribution.
    z = (line + 0.5 - mu_blend) / sigma_blend
    prob_over = 1 - _NORMAL.cdf(z)
    prob_over = min(max(prob_over, 0.0), 1.0)

    hit_rate_last10 = (
        sum(1 for v in last10_values if v > line) / len(last10_values) if last10_values else 0.0
    )

    confidence_label = _confidence_label(prob_over, games_played, min_games)

    return PredictionResult(
        player_id=0,
        stat_key=stat_key,
        line=line,
        prob_over=round(prob_over, 4),
        prob_under=round(1 - prob_over, 4),
        confidence_label=confidence_label,
        mu_season=round(mu_season, 3),
        mu_last5=round(mu_last5, 3),
        sigma_blend=round(sigma_blend, 3),
        hit_rate_last10=round(hit_rate_last10, 3),
        games_played_season=games_played,
        last5_values=last5_values,
        last10_values=last10_values,
        insufficient_sample=False,
    )


def _load_history(db: Session, player: Player, stat_key: str, season: int | None) -> StatHistory:
    query = (
        select(PlayerGameStat, Game.season)
        .join(Game, PlayerGameStat.game_id == Game.id)
        .where(PlayerGameStat.player_id == player.id)
        .where(PlayerGameStat.minutes_played > 0)
        .order_by(PlayerGameStat.game_date.desc())
    )
    rows = db.execute(query).all()

    if season is None and rows:
        season = max(s for _, s in rows)

    values_desc = [
        float(stat.stats.get(stat_key, 0.0))
        for stat, row_season in rows
        if season is None or row_season == season
    ]
    return StatHistory(values_desc=values_desc)


def predict(
    db: Session,
    player_id: int,
    stat_key: str,
    line: float,
    season: int | None = None,
) -> PredictionResult:
    """DB-facing entry point used by the API layer. Keeps a single call site
    so a future learned model can replace the internals of compute_prediction
    without touching callers.
    """
    player = db.get(Player, player_id)
    if player is None:
        raise ValueError(f"No player with id {player_id}")

    adapter = get_adapter(player.league)
    stat_defs = adapter.stat_def_map()
    if stat_key not in stat_defs:
        raise ValueError(f"Unknown stat_key {stat_key!r} for league {player.league!r}")

    history = _load_history(db, player, stat_key, season)
    result = compute_prediction(stat_key, line, history, stat_floor=stat_defs[stat_key].stat_floor)
    result.player_id = player_id
    return result
