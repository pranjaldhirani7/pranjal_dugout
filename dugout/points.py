"""Fantasy scoring with NumPy.

The scoring rules are the frozen course rules:

    Batting   1 point per run
              +1 per four, +2 per six
              bonus +8 at 30 runs, +16 at 50, +32 at 100 (the highest one only)
              -2 for a duck, unless the player's role is BOWL
    Bowling   25 per wicket (run outs are not the bowler's wicket)
              +8 if the wicket was bowled or lbw
              +12 per maiden over
              haul bonus +4 at 3 wickets, +8 at 4, +16 at 5 (the highest only)
    Fielding  8 per catch, 12 per stumping, 6 per run out
    Captain   points x 2        Vice-captain   points x 1.5
    Excluded  super overs; wides and no-balls are not balls faced
"""

import numpy as np

from dugout.tally import match_arrays

# The bonus tables, biggest first, so the first one that fits is the highest.
RUNS_BONUS = [(100, 32), (50, 16), (30, 8)]
HAUL_BONUS = [(5, 16), (4, 8), (3, 4)]

CAPTAIN_MULTIPLIER = 2.0
VICE_CAPTAIN_MULTIPLIER = 1.5


def total_runs(runs_off_bat):
    """Return the total runs scored off the bat, with one entry per ball."""

    return int(runs_off_bat.sum())


def count_boundaries(runs_off_bat, value):
    """Return how many balls went for exactly `value` runs off the bat."""

    return int((runs_off_bat == value).sum())


def balls_faced(legal_ball):
    """Return the number of balls faced; wides and no-balls do not count."""

    return int(legal_ball.sum())


def strike_rate(runs_off_bat, legal_ball):
    """Return runs per 100 balls faced, rounded to 2 decimal places."""

    faced = balls_faced(legal_ball)
    if faced == 0:
        return 0.0
    return round(total_runs(runs_off_bat) / faced * 100, 2)


def highest_bonus(value, table):
    """Return the largest bonus the value has earned, or 0 if it earned none."""

    for threshold, bonus in table:
        if value >= threshold:
            return bonus
    return 0


def is_duck(runs_off_bat, legal_ball, dismissed, role):
    """Return True for a dismissed non-bowler who scored 0 off a legal ball."""

    return bool(
        dismissed
        and total_runs(runs_off_bat) == 0
        and balls_faced(legal_ball) > 0
        and role != "BOWL"
    )


def batting_points(card, role):
    """Return the batting points in one tally card."""

    runs = total_runs(card["runs_off_bat"])
    points = runs
    points += count_boundaries(card["runs_off_bat"], 4)      # one extra per four
    points += 2 * count_boundaries(card["runs_off_bat"], 6)  # two extra per six
    points += highest_bonus(runs, RUNS_BONUS)
    if is_duck(card["runs_off_bat"], card["legal_ball"], card["dismissed"], role):
        points -= 2
    return int(points)


def overs_bowled(bowl_legal):
    """Return the number of overs bowled, counting six legal balls per over."""

    return round(balls_faced(bowl_legal) / 6, 1)


def economy(conceded, bowl_legal):
    """Return runs conceded per over, rounded to 2 decimal places."""

    legal = balls_faced(bowl_legal)
    if legal == 0:
        return 0.0
    return round(int(conceded.sum()) / legal * 6, 2)


def maiden_overs(conceded, bowl_legal, bowl_over):
    """Return how many maiden overs this bowler bowled."""

    maidens = 0
    for over in np.unique(bowl_over):
        in_this_over = bowl_over == over
        if conceded[in_this_over].sum() == 0 and bowl_legal[in_this_over].sum() >= 6:
            maidens += 1
    return int(maidens)


def bowling_points(card):
    """Return the bowling points in one tally card."""

    wickets = int(card["wickets_credited"])
    points = 25 * wickets
    points += 8 * int(card["bowled_or_lbw"])
    points += 12 * maiden_overs(
        card["conceded"], card["bowl_legal"], card["bowl_over"]
    )
    points += highest_bonus(wickets, HAUL_BONUS)
    return int(points)


def fielding_points(card):
    """Return 8 per catch, 12 per stumping and 6 per run out."""

    return int(8 * card["catches"] + 12 * card["stumpings"] + 6 * card["run_outs"])


def innings_worm(runs_off_bat):
    """Return the running total of the innings, ball by ball, as an array."""

    return np.cumsum(runs_off_bat)


def card_points(card, role):
    """Return one player's match as batting, bowling, fielding and total points."""

    batting = batting_points(card, role)
    bowling = bowling_points(card)
    fielding = fielding_points(card)
    return {
        "batting": batting,
        "bowling": bowling,
        "fielding": fielding,
        "total": batting + bowling + fielding,
        "role": role,
    }


def score_match(match, roles):
    """Return player name -> card_points for every player in one match file."""

    cards = match_arrays(match)
    return {
        name: card_points(card, roles.get(name, "BAT"))
        for name, card in cards.items()
    }


def multiplier_for(player, team):
    """Return 2.0 for the captain, 1.5 for the vice-captain, otherwise 1.0."""

    if team.captain and player.player_id == team.captain.player_id:
        return CAPTAIN_MULTIPLIER
    if team.vice_captain and player.player_id == team.vice_captain.player_id:
        return VICE_CAPTAIN_MULTIPLIER
    return 1.0


def team_match_points(team, match, roles):
    """Return one fantasy team's match total and a player-by-player breakdown."""

    scored = score_match(match, roles)
    players = []
    for player in team.players:
        card = scored.get(player.name)
        base = card["total"] if card else 0
        multiplier = multiplier_for(player, team)
        players.append({
            "name": player.name,
            "base": base,
            "multiplier": multiplier,
            "points": base * multiplier,
        })
    return {"total": sum(row["points"] for row in players), "players": players}


def team_season_points(team, matches, roles):
    """Return one fantasy team's total and per-match points, oldest first."""

    per_match = [team_match_points(team, match, roles)["total"] for match in matches]
    return {"total": sum(per_match), "per_match": per_match}
