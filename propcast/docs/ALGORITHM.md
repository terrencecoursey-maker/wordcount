# Prediction algorithm (v1)

Implemented in `backend/app/prediction/engine.py`. Given a player, a stat
(e.g. `pts`), and a line (e.g. 24.5), we estimate `P(stat > line)`.

## Why this approach

The requirement is to weight recent form (last 5 games) more heavily than
season/all-time averages, and to produce a probability + confidence that
the app can explain to the user — not just a number. A hand-tunable
statistical blend is more explainable and debuggable for a v1 than a
learned model with no production data yet to train on. `engine.predict()`
is the single call site the API depends on, so the internals can later be
swapped for a learned model (see "Future work" below) without touching
callers.

## The math

```
season_values = every stat value from games this season where minutes_played > 0
last5_values  = the 5 most recent of those (chronologically descending)
last10_values = the 10 most recent (used for a more stable variance estimate
                 than 5 points would give)

mu_season   = mean(season_values)
mu_last5    = mean(last5_values)          # falls back to mu_season if <5 games
sigma_season = population stdev(season_values)
sigma_recent = population stdev(last10_values)

ALPHA = 0.60   # weight on recent form; RECENT_FORM_ALPHA env var
mu_blend    = ALPHA * mu_last5 + (1 - ALPHA) * mu_season
sigma_blend = sqrt(ALPHA * sigma_recent^2 + (1 - ALPHA) * sigma_season^2)
sigma_blend = max(sigma_blend, stat_floor)   # per-stat floor, avoids
                                              # overconfidence on a tiny
                                              # or unusually consistent sample

# continuity correction: the stat is integer-valued, we're approximating
# with a continuous Normal distribution
z = (line + 0.5 - mu_blend) / sigma_blend
prob_over  = 1 - NormalCDF(z)
prob_under = 1 - prob_over

hit_rate_last10 = count(v > line for v in last10_values) / len(last10_values)
```

`confidence_label` (LOW/MEDIUM/HIGH) is derived from how far `prob_over`
sits from 0.5 (the "edge"), gated on games played this season:
- Fewer than `MIN_GAMES_FOR_CONFIDENCE` (default 5) games played → always
  `LOW`, regardless of how large the computed edge looks. Small samples
  produce artificially extreme probabilities; we don't want to present
  those as confident.
- edge ≥ 0.18 and ≥10 games played → `HIGH`
- edge ≥ 0.08 → `MEDIUM`
- otherwise → `LOW`

The API always returns `mu_season`, `mu_last5`, `sigma_blend`,
`hit_rate_last10`, and the raw `last5_values`/`last10_values` so the
mobile UI can show its work rather than presenting a bare percentage.

## Known simplification: Normal-for-everything

Modeling every stat as Normally distributed is a deliberate MVP
simplification. It's reasonable for high-count stats like points or
rebounds, but understates the skew of rare-event counting stats (blocks,
steals, 3-pointers made) where a Poisson or Negative-Binomial fit would be
more honest, especially near a low line (e.g. blocks over 0.5). Each
league adapter's `StatDef.distribution` field already flags which stats
are `"poisson"` candidates (see `app/leagues/nba.py`) — swapping the
Normal CDF for a Poisson CDF on those stat keys is a scoped v1.1 follow-up
that doesn't require touching the blending logic above.

## Future work: a learned model

Every served prediction is written to `prediction_log` (player, stat,
line, prob_over, confidence, model_version, timestamp), with an
`actual_result` column left null until a background job can backfill it
once the real game is played. Once enough labeled rows accumulate, a
logistic regression (or gradient-boosted model) over engineered features
— opponent defensive rating, home/away, rest days, minutes trend,
teammate injury status, in addition to the mu/sigma features above — could
replace `compute_prediction`'s internals. Because `engine.predict(db,
player_id, stat_key, line)` is the only function the API layer calls,
that swap doesn't require any changes to `app/api/routes/predictions.py`
or the mobile client.
