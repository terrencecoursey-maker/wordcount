from datetime import date

from pydantic import BaseModel, ConfigDict


class TeamOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    league: str
    name: str
    abbreviation: str
    conference: str | None = None
    division: str | None = None
    logo_url: str | None = None


class PlayerSummaryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    league: str
    full_name: str
    position: str | None = None
    headshot_url: str | None = None
    team: TeamOut | None = None


class SeasonAverageOut(BaseModel):
    stat_key: str
    avg_value: float
    std_dev: float
    games_played: int


class PlayerDetailOut(PlayerSummaryOut):
    season_averages: list[SeasonAverageOut] = []


class GameLogEntryOut(BaseModel):
    game_date: date
    minutes_played: float
    stats: dict[str, float]


class StatCategoryOut(BaseModel):
    stat_key: str
    display_name: str
    category: str


class LeagueOut(BaseModel):
    code: str
    name: str
    status: str
