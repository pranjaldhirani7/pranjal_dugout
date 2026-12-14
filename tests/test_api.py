"""API tests with TestClient. YOURS TO WRITE.

No server, no port, no uvicorn. TestClient calls your app directly:

    client = TestClient(app)
    response = client.get("/health")
    response.status_code        # 200
    response.json()             # the body, already parsed

Two fixtures give you ready-made request bodies:

    legal_body             a legal XI, as POST /teams expects it
    franchise_heavy_body   the same with eight from one franchise

A warning before you start. Your API saves registered teams to
data/teams.json, so the second time you run this suite the app starts with
the teams from the first run already in it. Assert on the team id that comes
back from your own POST. Never assert on how many teams exist.

Sessions 13 and 14.
"""

import copy

from fastapi.testclient import TestClient

from dugout.api import app

client = TestClient(app)


def test_health_is_ok():
    """200, and the body says status ok."""

    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.json()["players"] == 142


def test_players_filter_returns_only_bowlers():
    """GET /players?role=BOWL gives a non-empty list, all of them BOWL.

    Check that it is not empty as well. A filter that returns nothing passes
    an "all of them are bowlers" test without doing any work.
    """

    response = client.get("/players?role=BOWL")
    body = response.json()
    assert response.status_code == 200
    assert body["count"] > 0
    assert all(player["role"] == "BOWL" for player in body["players"])


def test_unknown_player_is_404():
    """GET /players/P999."""

    assert client.get("/players/P999").status_code == 404


def test_a_legal_team_is_registered(legal_body):
    """201, the credits stay within budget, and the team can be fetched back.

    Use the team_id from the response to GET the team again.
    """

    response = client.post("/teams", json=legal_body)
    assert response.status_code == 201
    created = response.json()
    team_id = created["team_id"]
    assert created["credits_used"] <= 100
    assert created["credits_left"] >= 0

    fetched = client.get(f"/teams/{team_id}")
    assert fetched.status_code == 200
    assert fetched.json()["team_id"] == team_id
    assert fetched.json()["team_name"] == legal_body["team_name"]


def test_a_franchise_heavy_team_is_refused(franchise_heavy_body):
    """400, and the message names the rule that was broken.

    Checking the status code proves it refused. Checking the message proves
    it refused for the right reason.
    """

    response = client.post("/teams", json=franchise_heavy_body)
    assert response.status_code == 400
    detail = str(response.json()["detail"])
    assert "Karachi Kings" in detail
    assert "maximum" in detail


def test_an_unknown_player_id_in_a_team_is_404(legal_body):
    """Copy legal_body, put P999 in the player list, and post it."""

    body = copy.deepcopy(legal_body)
    body["player_ids"][0] = "P999"
    response = client.post("/teams", json=body)
    assert response.status_code == 404
    assert "P999" in str(response.json()["detail"])


def test_a_team_that_was_never_registered_is_404():
    """GET /teams/9999."""

    assert client.get("/teams/9999").status_code == 404
