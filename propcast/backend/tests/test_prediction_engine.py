from app.prediction.engine import StatHistory, compute_prediction


def test_insufficient_sample_returns_neutral_low_confidence():
    result = compute_prediction("pts", 20.5, StatHistory(values_desc=[]), stat_floor=2.5)
    assert result.insufficient_sample is True
    assert result.prob_over == 0.5
    assert result.confidence_label == "LOW"


def test_consistent_high_scorer_over_low_line_is_high_confidence():
    # 10 games, all comfortably above the line -> should lean heavily OVER.
    values = [30, 32, 28, 31, 29, 33, 30, 31, 29, 32]
    history = StatHistory(values_desc=values)
    result = compute_prediction("pts", 20.5, history, stat_floor=2.5)

    assert result.prob_over > 0.9
    assert result.confidence_label == "HIGH"
    assert result.games_played_season == 10
    assert result.last5_values == values[:5]
    assert result.last10_values == values[:10]


def test_recent_form_is_weighted_more_than_season_average():
    # Season includes a cold start, but the last 5 games are much hotter --
    # mu_blend should sit closer to the last-5 average than the season one.
    cold_start = [10, 12, 11, 9, 10, 8, 9, 11]
    hot_last5 = [28, 30, 27, 29, 31]
    values_desc = hot_last5 + cold_start  # most-recent-first ordering
    history = StatHistory(values_desc=values_desc)

    result = compute_prediction("pts", 20.5, history, stat_floor=2.5, alpha=0.6)

    mu_season = sum(values_desc) / len(values_desc)
    mu_last5 = sum(hot_last5) / len(hot_last5)
    # mu_blend should be closer to mu_last5 than to mu_season given alpha=0.6
    assert abs(result.mu_last5 - mu_last5) < 0.01
    assert result.mu_season < result.mu_last5
    assert result.prob_over > 0.5  # blended mean is now above the line
    assert mu_season < 20.5 < mu_last5  # sanity: season alone wouldn't call this OVER


def test_low_sample_size_caps_confidence_at_low():
    # Only 2 games played this season -- even a big edge shouldn't be HIGH confidence.
    history = StatHistory(values_desc=[40, 38])
    result = compute_prediction("pts", 10.5, history, stat_floor=2.5, min_games=5)
    assert result.confidence_label == "LOW"
