from datetime import date, datetime

from sqlalchemy import (
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Team(Base):
    __tablename__ = "teams"
    __table_args__ = (UniqueConstraint("league", "external_id", name="uq_teams_league_external_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    external_id: Mapped[str] = mapped_column(String, index=True)
    league: Mapped[str] = mapped_column(String, index=True)
    name: Mapped[str] = mapped_column(String)
    abbreviation: Mapped[str] = mapped_column(String)
    conference: Mapped[str | None] = mapped_column(String, nullable=True)
    division: Mapped[str | None] = mapped_column(String, nullable=True)
    logo_url: Mapped[str | None] = mapped_column(String, nullable=True)

    players: Mapped[list["Player"]] = relationship(back_populates="team")


class Player(Base):
    __tablename__ = "players"
    __table_args__ = (UniqueConstraint("league", "external_id", name="uq_players_league_external_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    external_id: Mapped[str] = mapped_column(String, index=True)
    league: Mapped[str] = mapped_column(String, index=True)
    first_name: Mapped[str] = mapped_column(String)
    last_name: Mapped[str] = mapped_column(String, index=True)
    position: Mapped[str | None] = mapped_column(String, nullable=True)
    team_id: Mapped[int | None] = mapped_column(ForeignKey("teams.id"), nullable=True)
    headshot_url: Mapped[str | None] = mapped_column(String, nullable=True)
    active: Mapped[bool] = mapped_column(default=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    team: Mapped[Team | None] = relationship(back_populates="players")
    game_stats: Mapped[list["PlayerGameStat"]] = relationship(back_populates="player")

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}".strip()


class Game(Base):
    __tablename__ = "games"
    __table_args__ = (UniqueConstraint("league", "external_id", name="uq_games_league_external_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    external_id: Mapped[str] = mapped_column(String, index=True)
    league: Mapped[str] = mapped_column(String, index=True)
    game_date: Mapped[date] = mapped_column(Date, index=True)
    season: Mapped[int] = mapped_column(Integer, index=True)
    home_team_id: Mapped[int | None] = mapped_column(ForeignKey("teams.id"), nullable=True)
    away_team_id: Mapped[int | None] = mapped_column(ForeignKey("teams.id"), nullable=True)
    status: Mapped[str] = mapped_column(String, default="final")


class PlayerGameStat(Base):
    __tablename__ = "player_game_stats"
    __table_args__ = (UniqueConstraint("player_id", "game_id", name="uq_player_game"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    player_id: Mapped[int] = mapped_column(ForeignKey("players.id"), index=True)
    game_id: Mapped[int] = mapped_column(ForeignKey("games.id"), index=True)
    game_date: Mapped[date] = mapped_column(Date, index=True)
    minutes_played: Mapped[float] = mapped_column(Float, default=0.0)
    stats: Mapped[dict] = mapped_column(JSON, default=dict)

    player: Mapped[Player] = relationship(back_populates="game_stats")


class PlayerSeasonAverage(Base):
    __tablename__ = "player_season_averages"
    __table_args__ = (
        UniqueConstraint("player_id", "season", "stat_key", name="uq_player_season_stat"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    player_id: Mapped[int] = mapped_column(ForeignKey("players.id"), index=True)
    season: Mapped[int] = mapped_column(Integer)
    stat_key: Mapped[str] = mapped_column(String)
    avg_value: Mapped[float] = mapped_column(Float)
    std_dev: Mapped[float] = mapped_column(Float)
    games_played: Mapped[int] = mapped_column(Integer)
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())


class StatDefinition(Base):
    __tablename__ = "stat_definitions"
    __table_args__ = (UniqueConstraint("league", "stat_key", name="uq_league_stat_key"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    league: Mapped[str] = mapped_column(String, index=True)
    stat_key: Mapped[str] = mapped_column(String)
    display_name: Mapped[str] = mapped_column(String)
    category: Mapped[str] = mapped_column(String)
    distribution: Mapped[str] = mapped_column(String, default="normal")


class PredictionLog(Base):
    __tablename__ = "prediction_log"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    player_id: Mapped[int] = mapped_column(ForeignKey("players.id"), index=True)
    stat_key: Mapped[str] = mapped_column(String)
    line: Mapped[float] = mapped_column(Float)
    prob_over: Mapped[float] = mapped_column(Float)
    confidence_label: Mapped[str] = mapped_column(String)
    model_version: Mapped[str] = mapped_column(String, default="v1-normal-blend")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    actual_result: Mapped[str | None] = mapped_column(String, nullable=True)
