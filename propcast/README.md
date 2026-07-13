# Propcast

An NBA player prop over/under predictor: search a player, pick a stat and a
line, get a probability estimate blended from their season average and a
heavier-weighted average of their last 5 games played. Informational/
analytics tool only — no real-money betting features.

See `docs/DATA_SOURCE.md` for the BALLDONTLIE data source and `docs/ALGORITHM.md`
for the prediction math.

## Backend (`backend/`)

FastAPI + SQLAlchemy + Postgres (SQLite for local dev).

```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then set BALLDONTLIE_API_KEY
alembic upgrade head
uvicorn app.main:app --reload
pytest
```

Once you have a BALLDONTLIE API key, backfill NBA data with:

```bash
python -c "
from app.db.session import SessionLocal
from app.ingestion.sync_teams import sync_teams
from app.ingestion.sync_players import sync_players
from app.ingestion.sync_game_logs import sync_game_logs_for_league
from app.ingestion.scheduler import current_season
db = SessionLocal()
sync_teams(db, 'nba')
sync_players(db, 'nba')
sync_game_logs_for_league(db, 'nba', current_season())
"
```

## Mobile (`mobile/`)

Expo Router + TypeScript + NativeWind.

```bash
cd mobile
npm install
npm run start   # then open in Expo Go, or npm run web
```

Set `expo.extra.apiBaseUrl` in `app.json` (or override at runtime) to point
at your running backend — defaults to `http://localhost:8000`.

## Status

NBA-only MVP. NFL/NHL/MLB are stubbed as "coming soon" in `/leagues` — adding
one means writing a new `app/leagues/<league>.py` adapter and repeating the
ingestion/backfill steps above, per `docs/ALGORITHM.md` and the league
adapter pattern in `backend/app/leagues/base.py`.
