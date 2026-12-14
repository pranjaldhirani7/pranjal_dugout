"""The Dugout web API."""

import json
from collections import Counter

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from dugout.errors import InvalidTeamError, PlayerNotFoundError
from dugout.loader import load_players, load_teams_json, save_teams_json
from dugout.matches import load_match
from dugout.models import FantasyTeam
from dugout.points import team_match_points, team_season_points
from dugout.rules import MAX_CREDITS
from dugout.tally import player_roles
from dugout.twist import suggest

PLAYERS_CSV = "data/players.csv"
TEAMS_JSON = "data/teams.json"

app = FastAPI(
    title="Dugout API",
    version="3.0",
    description="Browse the PSL player pool, register teams and score a season.",
)

# Loaded once, when the server starts, not on every request
players = load_players(PLAYERS_CSV)
SEASON = [load_match(f"data/matches/match_{number:02d}.json") for number in range(1, 13)]
ROLES = player_roles(players)

# Registered teams: team id -> FantasyTeam
teams = {}
try:
    for team in load_teams_json(TEAMS_JSON, players):
        teams[len(teams) + 1] = team
except (FileNotFoundError, json.JSONDecodeError, PlayerNotFoundError):
    # No usable registrations yet. The first POST /teams creates the file.
    pass


class TeamIn(BaseModel):
    """The shape of the JSON body that POST /teams expects."""

    team_name: str = Field(min_length=1, max_length=40)
    owner: str = Field(min_length=1, max_length=40)
    player_ids: list[str] = Field(min_length=1, max_length=15)
    captain: str
    vice_captain: str


def next_team_id():
    """Team ids start at 1 and count up. Teams are never deleted."""

    return max(teams, default=0) + 1


def team_details(team_id, team):
    """Return one registered team as a dict of plain values."""

    used = team.total_credits()
    return {
        "team_id": team_id,
        "team_name": team.team_name,
        "owner": team.owner,
        "players": [player.to_dict() for player in team.players],
        "captain": team.captain.name,
        "vice_captain": team.vice_captain.name,
        "credits_used": used,
        # round() avoids replies such as 2.5000000000000018
        "credits_left": round(MAX_CREDITS - used, 1),
        "count_by_role": team.count_by_role(),
    }


@app.get("/health")
def health():
    """Say that the server is up, and how many players and teams it holds."""

    return {"status": "ok", "players": len(players), "teams": len(teams)}


@app.get("/players")
def list_players(role: str | None = None, franchise: str | None = None):
    """Return the player pool, filtered by role and franchise if asked."""

    found = []
    for player in players.values():
        if role and player.role != role.upper():
            continue
        if franchise and player.franchise.lower() != franchise.lower():
            continue
        found.append(player.to_dict())
    return {"count": len(found), "players": found}


@app.get("/franchises")
def list_franchises():
    """Return each franchise and the number of players it has (Part B1)."""

    counts = Counter(player.franchise for player in players.values())
    return {
        "count": len(counts),
        "franchises": [
            {"franchise": name, "players": count}
            for name, count in sorted(counts.items())
        ],
    }


@app.get("/players/{player_id}")
def get_player(player_id: str):
    """Return one player by id, or 404 if there is no such player."""

    if player_id not in players:
        raise HTTPException(status_code=404, detail=f"No player with id {player_id}")
    return players[player_id].to_dict()


@app.post("/teams", status_code=201)
def register_team(team_in: TeamIn):
    """Register a fantasy team.

    201 and the new team id if the team is legal.
    404 if one of the player ids does not exist.
    400 if the team exists but breaks a league rule.
    """

    try:
        # model_dump() turns the Pydantic model back into a plain dict
        team = FantasyTeam.from_dict(team_in.model_dump(), players)
    except PlayerNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))

    try:
        team.validate()
    except InvalidTeamError as error:
        raise HTTPException(
            status_code=400,
            detail={"message": str(error), "problems": error.problems},
        )

    team_id = next_team_id()
    teams[team_id] = team
    save_teams_json(TEAMS_JSON, list(teams.values()))
    return team_details(team_id, team)


@app.get("/teams")
def list_teams():
    """Return every registered team, oldest first."""

    return {
        "count": len(teams),
        "teams": [
            {
                "team_id": team_id,
                "team_name": team.team_name,
                "owner": team.owner,
                "credits_used": team.total_credits(),
            }
            for team_id, team in sorted(teams.items())
        ],
    }


@app.get("/teams/{team_id}")
def get_team(team_id: int):
    """Return one registered team by id, or 404 if it was never registered."""

    if team_id not in teams:
        raise HTTPException(
            status_code=404, detail=f"No team registered with id {team_id}"
        )
    return team_details(team_id, teams[team_id])


@app.get("/teams/{team_id}/points")
def get_team_points(team_id: int):
    """Return one registered team's season total and latest-match breakdown."""

    if team_id not in teams:
        raise HTTPException(
            status_code=404, detail=f"No team registered with id {team_id}"
        )

    team = teams[team_id]
    scored = team_season_points(team, SEASON, ROLES)
    latest = team_match_points(team, SEASON[-1], ROLES)
    return {
        "team_id": team_id,
        "team_name": team.team_name,
        "owner": team.owner,
        "matches_played": len(SEASON),
        "total_points": scored["total"],
        "per_match": scored["per_match"],
        "players": latest["players"],
    }


@app.get("/teams/{team_id}/suggest")
def suggest_team(team_id: int):
    """Return the auto-pick twist for one registered team.

    The suggestion is the same legal XI regardless of which team is asked for;
    the registered team is included only as the baseline to beat.
    """

    if team_id not in teams:
        raise HTTPException(
            status_code=404, detail=f"No team registered with id {team_id}"
        )

    registered = teams[team_id]
    baseline_points = team_season_points(registered, SEASON, ROLES)["total"]
    answer = suggest(players, SEASON, ROLES)
    answer["team_id"] = team_id
    answer["registered_team"] = {
        "team_name": registered.team_name,
        "owner": registered.owner,
        "total_points": baseline_points,
    }
    answer["improvement"] = round(answer["season_points"] - baseline_points, 1)
    return answer
