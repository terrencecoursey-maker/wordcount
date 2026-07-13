# Data source: BALLDONTLIE

Propcast uses [BALLDONTLIE](https://www.balldontlie.io/) (docs at
https://docs.balldontlie.io/) as its sports data provider. It was chosen
over Sportradar/SportsDataIO (enterprise pricing, higher cost for an MVP)
and single-league free APIs (no consistent schema/pricing across leagues)
because it covers NBA, NFL, NHL, and MLB under one account and one
consistent pricing model.

## Pricing tiers (as researched; reconfirm before purchasing)

| Tier | Price | Adds |
|---|---|---|
| Free | $0 | Teams, players, games. 5 req/min. |
| ALL-STAR | $9.99/mo | Player stats, active players, injuries, standings. 60 req/min. |
| GOAT | $39.99/mo | Season stats, player splits, betting odds/player props, lineups. 600 req/min. |

**Unverified assumption — verify in Phase 0 before subscribing:** whether
ALL-STAR's "player stats" endpoint returns per-game stat rows (what this
app needs to compute "last 5 games played") or only season aggregates. If
only aggregates are available below GOAT, NBA (and each subsequent league)
will require the GOAT tier. Spike-test with a real trial/subscription and
a `curl` against the stats endpoint for a single well-known player before
committing budget.

```bash
curl -H "Authorization: <API_KEY>" \
  "https://nba.balldontlie.io/v1/stats?player_ids[]=237&seasons[]=2024&per_page=10"
```

Confirm the response contains one row per game (with a `game` object and
per-game counting stats), not a single season-total row.

## Endpoint shape (unverified — confirm against live docs)

BALLDONTLIE appears to serve each league from its own subdomain
(`nba.balldontlie.io`, `nfl.balldontlie.io`, `nhl.balldontlie.io`,
`mlb.balldontlie.io`), each exposing a `/v1/...` path (`/v1/teams`,
`/v1/players/active`, `/v1/stats`). `app/ingestion/balldontlie_client.py`
is built around this shape via `BALLDONTLIE_BASE_URL_TEMPLATE` in
`app/core/config.py`. If the real API instead uses a single host with a
per-league path prefix, only `balldontlie_base_url_template` needs to
change — the rest of the ingestion code is unaffected.

## What we do and don't store

- **Cached locally** (refreshed on a schedule): teams, rosters, per-game
  player stat lines, computed season/rolling aggregates.
- **Not stored at all:** betting odds or sportsbook lines. The "line" a
  user evaluates a prediction against is typed in by the user, not pulled
  from BALLDONTLIE's odds/player-props data — this keeps the product a
  stats/analytics tool rather than a betting-odds aggregator, and avoids
  redistributing licensed odds data.

## Before shipping

Read BALLDONTLIE's Terms of Service for:
- Redistribution rights (are we allowed to display derived stats in a
  shipped consumer app, vs. internal/personal use only?)
- Any caching-duration limits or required attribution.
- Rate limit behavior during the full-roster backfill (Phase 2) — with
  450+ active NBA players and a full season of game logs, a 60 req/min
  cap means the initial backfill should run as a long-lived background
  job (see `app/ingestion/sync_game_logs.py::sync_game_logs_for_league`,
  which commits per-player so it's safe to interrupt and resume), not
  synchronously in a request.
