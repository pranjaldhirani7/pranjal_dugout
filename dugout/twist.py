"""My twist: a greedy auto-pick for a legal XI.

Given the points every player has actually scored in the 12 released matches
and what each player costs, this module picks the best value under the league
rules. "Best value" means season fantasy points per credit. The method is a
greedy one, not a full optimiser: it fills each role's minimum first, then
spends the remaining slots on the best value still available. It cannot prove
there is no better XI, but it is fast, explainable, and legal.
"""

from collections import Counter

from dugout.models import FantasyTeam
from dugout.points import score_match, team_season_points
from dugout.rules import MAX_CREDITS, MAX_FROM_ONE_FRANCHISE, ROLE_LIMITS

# The number of players of each role a team must have before it may add extras.
ROLE_MINIMUMS = {"WK": 1, "BAT": 3, "AR": 1, "BOWL": 3}


def season_totals(players, matches, roles):
    """Return player_id -> unmultiplied fantasy points across the season.

    Match files name players, while the player pool is keyed by id, so the
    name-to-id map is built once. Players who never appeared keep a zero.
    """

    by_name = {player.name: player for player in players.values()}
    totals = {player_id: 0 for player_id in players}

    for match in matches:
        for name, card in score_match(match, roles).items():
            player = by_name.get(name)
            if player is not None:
                totals[player.player_id] += card["total"]

    return totals


def ranked_players(players, totals):
    """Return players in value order: points per credit, then points, then id.

    Ties are broken deterministically by total points and id so the suggestion
    does not change between runs.
    """

    return sorted(
        players.values(),
        key=lambda player: (
            -totals[player.player_id] / player.credits,
            -totals[player.player_id],
            player.player_id,
        ),
    )


def pick_team(players, matches, roles):
    """Return the suggested FantasyTeam and its season point totals.

    A player may be added only if the role maximum, franchise maximum and 100
    credit budget all still hold after the addition. Mandatory role slots are
    filled first, so a greedy run cannot finish with, say, six bowlers and no
    wicket-keeper.
    """

    totals = season_totals(players, matches, roles)
    ranked = ranked_players(players, totals)
    team = FantasyTeam("Auto Pick", "Dugout")
    franchises = Counter()

    def already_picked(player):
        return any(picked is player for picked in team.players)

    def role_count(role):
        return sum(1 for picked in team.players if picked.role == role)

    def may_add(player):
        if already_picked(player):
            return False
        if role_count(player.role) >= ROLE_LIMITS[player.role][1]:
            return False
        if franchises[player.franchise] >= MAX_FROM_ONE_FRANCHISE:
            return False
        return team.total_credits() + player.credits <= MAX_CREDITS

    def add_best_for(role, how_many):
        added = 0
        for player in ranked:
            if added == how_many:
                break
            if player.role == role and may_add(player):
                team.add_player(player)
                franchises[player.franchise] += 1
                added += 1
        if added != how_many:
            raise ValueError(f"Could not fill {how_many} {role} slot(s) legally")

    for role in ("WK", "BAT", "AR", "BOWL"):
        add_best_for(role, ROLE_MINIMUMS[role])

    for player in ranked:
        if len(team.players) == 11:
            break
        if may_add(player):
            team.add_player(player)
            franchises[player.franchise] += 1

    # The captain plays twice and the vice-captain 1.5 times, so the two
    # highest season scorers in the XI take those roles.
    best_two = sorted(team.players, key=lambda player: -totals[player.player_id])[:2]
    team.set_captain(best_two[0], best_two[1])

    problems = team.check_rules()
    if problems:
        raise ValueError("Auto-pick produced an illegal team: " + "; ".join(problems))

    return team, totals


def suggest(players, matches, roles):
    """Return the auto-pick as plain values, ready for JSON.

    The reply carries both the selected players and the numbers behind the
    choice, so a reader can see why each one was picked without reading code.
    """

    team, totals = pick_team(players, matches, roles)
    selected = [
        {
            "player_id": player.player_id,
            "name": player.name,
            "role": player.role,
            "franchise": player.franchise,
            "credits": player.credits,
            "points": totals[player.player_id],
            "points_per_credit": round(
                totals[player.player_id] / player.credits, 2
            ),
        }
        for player in team.players
    ]

    return {
        "method": "greedy by season points per credit",
        "team_name": team.team_name,
        "owner": team.owner,
        "matches_played": len(matches),
        "player_ids": [player.player_id for player in team.players],
        "players": selected,
        "captain": team.captain.player_id,
        "vice_captain": team.vice_captain.player_id,
        "credits_used": team.total_credits(),
        "credits_left": round(MAX_CREDITS - team.total_credits(), 1),
        "count_by_role": team.count_by_role(),
        "season_points": team_season_points(team, matches, roles)["total"],
        "legal": not team.check_rules(),
        "problems": team.check_rules(),
    }
