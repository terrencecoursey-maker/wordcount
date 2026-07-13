def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_list_leagues(client):
    response = client.get("/leagues")
    assert response.status_code == 200
    codes = {league["code"] for league in response.json()}
    assert codes == {"nba", "nfl", "nhl", "mlb"}


def test_search_players(client, seeded_player):
    response = client.get("/players", params={"league": "nba", "search": "Test"})
    assert response.status_code == 200
    players = response.json()
    assert len(players) == 1
    assert players[0]["full_name"] == "Test Player"


def test_get_player_detail(client, seeded_player):
    response = client.get(f"/players/{seeded_player.id}")
    assert response.status_code == 200
    assert response.json()["full_name"] == "Test Player"


def test_player_game_log(client, seeded_player):
    response = client.get(f"/players/{seeded_player.id}/game-log", params={"limit": 5})
    assert response.status_code == 200
    rows = response.json()
    assert len(rows) == 5
    assert rows[0]["stats"]["pts"] == 30  # most recent game first


def test_prediction_endpoint(client, seeded_player):
    response = client.post(
        "/predictions",
        json={"player_id": seeded_player.id, "stat_key": "pts", "line": 20.5},
    )
    assert response.status_code == 200
    body = response.json()
    assert 0.0 <= body["prob_over"] <= 1.0
    assert body["prob_over"] + body["prob_under"] == 1.0
    assert body["games_played_season"] == 8


def test_prediction_unknown_stat_key_returns_400(client, seeded_player):
    response = client.post(
        "/predictions",
        json={"player_id": seeded_player.id, "stat_key": "not_a_stat", "line": 10},
    )
    assert response.status_code == 400


def test_prediction_unknown_player_returns_400(client):
    response = client.post(
        "/predictions",
        json={"player_id": 9999, "stat_key": "pts", "line": 10},
    )
    assert response.status_code == 400
