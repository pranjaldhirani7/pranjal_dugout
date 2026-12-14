"""Asking questions of a whole season with pandas.

The data is data/deliveries.csv: last season's PSL, one row per ball. It is
last season rather than this one on purpose: last season is finished, which is
exactly what you want when looking for players who are worth their credits.

The columns, once:

    match_id        M01 to M34
    date            the day it was played
    venue           one of four grounds
    innings         1 or 2
    batting_team, bowling_team
    over            0 to 19. Cricsheet numbers overs from 0, not 1
    ball_in_over    1, 2, 3 ... and more than 6 when there were wides
    batter, bowler, non_striker
    runs_off_bat    runs the bat scored
    extras          every extra on that ball added together
    wides, noballs, byes, legbyes    the extras, split out
    total_runs      runs_off_bat + extras: what went on the scoreboard
    legal_ball      1 if the ball counted, 0 for a wide or a no-ball
    wicket_kind     "bowled", "caught", "run out" ... empty if nobody was out
    player_out      who was out, empty if nobody was
    fielder         the fielder credited, empty if there was none
"""

import pandas as pd

from dugout.tally import BOWLER_WICKETS


def load_deliveries(path="data/deliveries.csv"):
    """Return the deliveries file as a DataFrame, with empty text as ''.

    Most rows have no wicket. Reading the empty text columns as empty strings
    rather than NaN means every question of the form wicket_kind != '' works.
    """

    return pd.read_csv(path, keep_default_na=False)


def add_flags(deliveries):
    """Return a copy with is_four, is_six, is_wicket and is_dot columns."""

    frame = deliveries.copy()
    frame["is_four"] = frame["runs_off_bat"] == 4
    frame["is_six"] = frame["runs_off_bat"] == 6
    frame["is_wicket"] = frame["wicket_kind"] != ""
    # A leg bye is not a dot ball, so use total_runs, not runs_off_bat.
    frame["is_dot"] = frame["total_runs"] == 0
    return frame


def most_sixes(deliveries, how_many=5):
    """Return the batters who hit the most sixes, as name -> count."""

    frame = deliveries if "is_six" in deliveries else add_flags(deliveries)
    return frame[frame["is_six"]]["batter"].value_counts().head(how_many)


def most_dot_balls(deliveries, how_many=5):
    """Return the bowlers who bowled the most dot balls, as name -> count."""

    frame = deliveries if "is_dot" in deliveries else add_flags(deliveries)
    return frame[frame["is_dot"]]["bowler"].value_counts().head(how_many)


def highest_scoring_venue(deliveries):
    """Return venue -> total runs, matches and runs per match, highest first."""

    summary = deliveries.groupby("venue").agg(
        total_runs=("total_runs", "sum"),
        matches=("match_id", "nunique"),
    )
    summary["runs_per_match"] = (summary["total_runs"] / summary["matches"]).round(1)
    return summary.sort_values("runs_per_match", ascending=False)


def run_rate_by_phase(deliveries):
    """Return runs per over in the powerplay, middle and death overs."""

    phases = [
        ("powerplay", deliveries["over"] < 6),
        ("middle", (deliveries["over"] >= 6) & (deliveries["over"] < 15)),
        ("death", deliveries["over"] >= 15),
    ]
    rates = {}
    for name, mask in phases:
        balls = deliveries.loc[mask, "legal_ball"].sum()
        rates[name] = round(deliveries.loc[mask, "total_runs"].sum() / balls * 6, 2)
    return pd.Series(rates)


def strike_rates(deliveries, min_balls=200):
    """Return batter -> runs, balls faced and strike rate, fastest first."""

    summary = deliveries.groupby("batter").agg(
        runs=("runs_off_bat", "sum"),
        balls_faced=("legal_ball", "sum"),
    )
    summary = summary[summary["balls_faced"] >= min_balls]
    summary["strike_rate"] = (summary["runs"] / summary["balls_faced"] * 100).round(2)
    return summary.sort_values("strike_rate", ascending=False)


def wickets_by_bowler(deliveries, how_many=5):
    """Return the leading wicket-takers; run out is not a bowler's wicket."""

    credited = deliveries[deliveries["wicket_kind"].isin(BOWLER_WICKETS)]
    return credited["bowler"].value_counts().head(how_many)


def main():
    """Load the season once, then print the six answers with headings."""

    deliveries = add_flags(load_deliveries())

    print("1. Most sixes in the season")
    print(most_sixes(deliveries).to_string())
    print()

    print("2. Most dot balls bowled")
    print(most_dot_balls(deliveries).to_string())
    print()

    print("3. Highest-scoring ground, per match")
    print(highest_scoring_venue(deliveries).to_string())
    print()

    print("4. Run rate by phase of the innings")
    print(run_rate_by_phase(deliveries).to_string())
    print()

    print("5. Fastest batters who faced at least 200 balls")
    print(strike_rates(deliveries).to_string())
    print()

    print("6. Most wickets taken")
    print(wickets_by_bowler(deliveries).to_string())


if __name__ == "__main__":
    main()
