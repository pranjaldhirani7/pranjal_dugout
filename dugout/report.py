"""The season report, and the class leaderboard.

build_report() describes last season, player by player: what they scored, how
fast, what they took, and how many fantasy points each of their credits bought.
class_leaderboard() describes this season, team by team, after the matches
released so far. The first is history; the second is the live league.
"""

import numpy as np
import pandas as pd

from dugout.matches import load_match
from dugout.points import team_season_points
from dugout.tally import BOWLER_WICKETS


def per_match_tallies(deliveries):
    """Return one row per match per player, indexed by player, with all counts.

    The four groupbys are batting, bowling, maidens and fielding. Joining them
    with outer merges keeps every player who appeared in any discipline; the
    gaps mean "none" here, so they are filled with 0 before any arithmetic.
    """

    frame = deliveries.copy()
    frame["bowler_conceded"] = frame["runs_off_bat"] + frame["wides"] + frame["noballs"]

    batting = frame.groupby(["match_id", "batter"]).agg(
        runs=("runs_off_bat", "sum"),
        balls_faced=("legal_ball", "sum"),
        fours=("runs_off_bat", lambda runs: int((runs == 4).sum())),
        sixes=("runs_off_bat", lambda runs: int((runs == 6).sum())),
    ).reset_index().rename(columns={"batter": "player"})

    # A non-striker can be run out on a ball faced by somebody else, so a
    # dismissal is found by player_out, not by the batter column.
    dismissals = (
        frame[frame["player_out"] != ""]
        .groupby(["match_id", "player_out"]).size().reset_index(name="dismissed")
        .rename(columns={"player_out": "player"})
    )
    dismissals["dismissed"] = True

    bowling = frame.groupby(["match_id", "bowler"]).agg(
        conceded=("bowler_conceded", "sum"),
        legal_balls=("legal_ball", "sum"),
        wickets=("wicket_kind", lambda kinds: int(kinds.isin(BOWLER_WICKETS).sum())),
        bowled_or_lbw=("wicket_kind", lambda kinds: int(kinds.isin(["bowled", "lbw"]).sum())),
    ).reset_index().rename(columns={"bowler": "player"})

    overs = frame.groupby(["match_id", "bowler", "over"]).agg(
        conceded=("bowler_conceded", "sum"),
        legal_balls=("legal_ball", "sum"),
    ).reset_index()
    overs["maiden"] = (
        (overs["conceded"] == 0) & (overs["legal_balls"] >= 6)
    ).astype(int)
    maidens = overs.groupby(["match_id", "bowler"])["maiden"].sum().reset_index(
        name="maidens"
    ).rename(columns={"bowler": "player"})

    wickets = frame[frame["wicket_kind"] != ""]
    caught = wickets[wickets["wicket_kind"].isin(["caught", "caught and bowled"])]
    caught_player = caught["fielder"].where(caught["fielder"] != "", caught["bowler"])
    fielding = [
        caught.assign(player=caught_player).groupby(["match_id", "player"]).size()
        .reset_index(name="catches"),
        wickets[wickets["wicket_kind"] == "stumped"]
        .groupby(["match_id", "fielder"]).size().reset_index(name="stumpings")
        .rename(columns={"fielder": "player"}),
        wickets[wickets["wicket_kind"] == "run out"]
        .groupby(["match_id", "fielder"]).size().reset_index(name="run_outs")
        .rename(columns={"fielder": "player"}),
    ]
    fielding = pd.concat(fielding, ignore_index=True).groupby(
        ["match_id", "player"], as_index=False
    ).sum()

    tallies = batting.merge(bowling, on=["match_id", "player"], how="outer")
    tallies = tallies.merge(maidens, on=["match_id", "player"], how="outer")
    tallies = tallies.merge(fielding, on=["match_id", "player"], how="outer")
    tallies = tallies.merge(dismissals, on=["match_id", "player"], how="outer")
    tallies = tallies.fillna(0)
    tallies["dismissed"] = tallies["dismissed"].astype(bool)
    return tallies.set_index("player")


def add_match_points(tallies, roles):
    """Return the per-match tallies with batting, bowling, fielding and total."""

    result = tallies.copy()
    runs = result["runs"]
    role = pd.Series([roles.get(name, "BAT") for name in result.index], index=result.index)
    duck = (
        result["dismissed"] & (runs == 0) & (result["balls_faced"] >= 1) & (role != "BOWL")
    )
    milestone = np.select(
        [runs >= 100, runs >= 50, runs >= 30], [32, 16, 8], default=0
    )
    result["batting_points"] = (
        runs + result["fours"] + 2 * result["sixes"] + milestone - 2 * duck.astype(int)
    )

    wickets = result["wickets"]
    haul = np.select([wickets >= 5, wickets >= 4, wickets >= 3], [16, 8, 4], default=0)
    result["bowling_points"] = (
        25 * wickets + 8 * result["bowled_or_lbw"] + 12 * result["maidens"] + haul
    )

    result["fielding_points"] = (
        8 * result["catches"] + 12 * result["stumpings"] + 6 * result["run_outs"]
    )
    result["total_points"] = (
        result["batting_points"] + result["bowling_points"] + result["fielding_points"]
    )
    return result


def build_report(deliveries, players):
    """Return the season report, one row per player, sorted by total points.

    Bonuses are applied to per-match rows before they are summed: a man with
    thirteen scores of 40 has not earned a century. Credits come from a left
    join, so the 49 players no longer in the pool keep their rows and simply
    have no price and no points per credit.
    """

    roles = {player.name: player.role for player in players.values()}
    credits = {player.name: player.credits for player in players.values()}
    scored = add_match_points(per_match_tallies(deliveries), roles)

    season = scored.groupby("player").agg(
        matches=("match_id", "nunique"),
        runs=("runs", "sum"),
        balls_faced=("balls_faced", "sum"),
        fours=("fours", "sum"),
        sixes=("sixes", "sum"),
        wickets=("wickets", "sum"),
        legal_balls=("legal_balls", "sum"),
        runs_conceded=("conceded", "sum"),
        maidens=("maidens", "sum"),
        catches=("catches", "sum"),
        stumpings=("stumpings", "sum"),
        run_outs=("run_outs", "sum"),
        batting_points=("batting_points", "sum"),
        bowling_points=("bowling_points", "sum"),
        fielding_points=("fielding_points", "sum"),
        total_points=("total_points", "sum"),
    )

    balls = season["balls_faced"]
    season["strike_rate"] = np.round(
        np.where(balls > 0, season["runs"] / balls * 100, np.nan), 2
    )
    legal = season["legal_balls"]
    # Six legal balls make an over, so 188 balls is 31.3 overs.
    season["overs_bowled"] = np.round(legal / 6, 1)
    season["economy"] = np.round(
        np.where(legal > 0, season["runs_conceded"] / legal * 6, np.nan), 2
    )
    season["credits"] = season.index.map(credits)
    season["points_per_credit"] = np.round(
        season["total_points"] / season["credits"], 2
    )

    columns = [
        "player", "matches", "runs", "balls_faced", "strike_rate", "fours",
        "sixes", "wickets", "overs_bowled", "runs_conceded", "economy",
        "maidens", "catches", "stumpings", "run_outs", "batting_points",
        "bowling_points", "fielding_points", "total_points", "credits",
        "points_per_credit",
    ]
    report = season.reset_index()[columns]
    return report.sort_values("total_points", ascending=False).reset_index(drop=True)


def best_value(report, min_points=200):
    """Return players with at least min_points, sorted by points per credit."""

    enough = report[report["total_points"] >= min_points]
    return enough.dropna(subset=["points_per_credit"]).sort_values(
        "points_per_credit", ascending=False
    )


def class_leaderboard(teams, matches, roles):
    """Return the class leaderboard, highest total first, ranked from 1."""

    rows = []
    for team in teams:
        scored = team_season_points(team, matches, roles)
        rows.append({
            "owner": team.owner,
            "team_name": team.team_name,
            "total_points": scored["total"],
        })
    table = pd.DataFrame(rows).sort_values("total_points", ascending=False)
    table = table.reset_index(drop=True)
    table.insert(0, "rank", range(1, len(table) + 1))
    return table


def main():
    """Build both tables, print them, and save report.csv without an index."""

    from dugout.loader import load_players, load_teams
    from dugout.season import load_deliveries
    from dugout.tally import player_roles

    players = load_players("data/players.csv")
    report = build_report(load_deliveries(), players)
    report.to_csv("report.csv", index=False)

    print("Season report, highest total first")
    print(report.head(15).to_string(index=False))
    print()

    print("Best value, at least 200 points")
    print(best_value(report).head(10).to_string(index=False))
    print()

    roles = player_roles(players)
    teams = load_teams("data/class_teams.csv", players)
    matches = [load_match(f"data/matches/match_{n:02d}.json") for n in range(1, 13)]
    print("Class leaderboard after match 12")
    print(class_leaderboard(teams, matches, roles).to_string(index=False))
    print()
    print("Saved report.csv with 21 columns and no index.")


if __name__ == "__main__":
    main()
