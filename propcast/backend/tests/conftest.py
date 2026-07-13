import os
from datetime import date, timedelta

os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.models import Base, Game, Player, PlayerGameStat, Team
from app.db.session import get_db
from app.main import app


@pytest.fixture()
def db_session():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture()
def client(db_session):
    def _override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = _override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def seeded_player(db_session):
    team = Team(league="nba", external_id="1", name="Test Team", abbreviation="TST")
    db_session.add(team)
    db_session.flush()

    player = Player(
        league="nba",
        external_id="100",
        first_name="Test",
        last_name="Player",
        position="G",
        team_id=team.id,
        active=True,
    )
    db_session.add(player)
    db_session.flush()

    today = date.today()
    for i, pts in enumerate([30, 28, 32, 25, 29, 20, 22, 18]):
        game = Game(
            league="nba",
            external_id=f"g{i}",
            game_date=today - timedelta(days=i * 2),
            season=today.year,
        )
        db_session.add(game)
        db_session.flush()
        db_session.add(
            PlayerGameStat(
                player_id=player.id,
                game_id=game.id,
                game_date=game.game_date,
                minutes_played=32.0,
                stats={"pts": pts, "reb": 5, "ast": 4},
            )
        )
    db_session.commit()
    return player
