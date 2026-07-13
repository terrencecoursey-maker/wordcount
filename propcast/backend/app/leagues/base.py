from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class StatDef:
    key: str
    display_name: str
    category: str
    # "normal" for high-count/continuous-ish stats, "poisson" for rare-event
    # counting stats (blocks, steals, home runs, ...). See docs/ALGORITHM.md.
    distribution: str = "normal"
    # Floor applied to sigma so a tiny/consistent sample doesn't produce a
    # falsely overconfident prediction.
    stat_floor: float = 1.0


class LeagueAdapter(ABC):
    """Isolates per-league stat field names/shapes from the shared DB schema,
    ingestion pipeline, prediction engine, and API. Adding a new league means
    writing one new adapter, not touching shared code."""

    league_code: str

    @property
    @abstractmethod
    def stat_defs(self) -> list[StatDef]:
        ...

    @abstractmethod
    def extract_stats(self, raw_stat_row: dict) -> dict[str, float]:
        """Map a raw BALLDONTLIE stat-row payload to this league's stat_key -> value dict."""

    @abstractmethod
    def extract_minutes(self, raw_stat_row: dict) -> float:
        """Return minutes/time-on-field played in the game, used to decide
        whether a game counts toward 'last 5 games played' (excludes DNPs)."""

    def stat_def_map(self) -> dict[str, StatDef]:
        return {sd.key: sd for sd in self.stat_defs}
