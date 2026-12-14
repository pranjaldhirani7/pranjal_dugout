"""Fantasy team rules.

Every check_* function takes a FantasyTeam and returns a list of error
messages. An empty list means the team passed that check. Keeping the limits
here means each number appears exactly once in the project.
"""

TEAM_SIZE = 11
MAX_CREDITS = 100
MAX_FROM_ONE_FRANCHISE = 7

# role -> (minimum, maximum) number of players allowed in a team
ROLE_LIMITS = {
    "WK": (1, 2),
    "BAT": (3, 5),
    "AR": (1, 3),
    "BOWL": (3, 5),
}


def check_players_count(team):
    """The team must have exactly TEAM_SIZE players."""

    if len(team.players) != TEAM_SIZE:
        return [f"Team must have {TEAM_SIZE} players, but has {len(team.players)}"]
    return []


def check_budget(team):
    """The team's total credits must not exceed MAX_CREDITS."""

    total = team.total_credits()

    if total > MAX_CREDITS:
        return [f"Team has {total} credits, but maximum is {MAX_CREDITS}"]
    return []


def check_franchise_limit(team):
    """No more than MAX_FROM_ONE_FRANCHISE players from a single franchise."""

    errors = []

    for franchise, count in team.count_by_franchise().items():
        if count > MAX_FROM_ONE_FRANCHISE:
            errors.append(
                f"Team has {count} players from {franchise}, "
                f"but maximum is {MAX_FROM_ONE_FRANCHISE}"
            )

    return errors


def check_roles(team):
    """Each role must have between its minimum and maximum number of players."""

    counts = team.count_by_role()
    errors = []

    for role, (low, high) in ROLE_LIMITS.items():
        count = counts[role]
        if count < low or count > high:
            errors.append(
                f"Team has {count} players with role {role}, "
                f"but must have between {low} and {high}"
            )

    return errors


def check_captains(team):
    """Captain and vice-captain must be chosen, be in the team, and be different."""

    # Stop early: the checks below would crash on None
    if team.captain is None or team.vice_captain is None:
        return ["Team must have both a captain and a vice-captain"]

    errors = []

    if team.captain not in team.players:
        errors.append(f"Captain {team.captain.name} is not in the team")

    if team.vice_captain not in team.players:
        errors.append(f"Vice-captain {team.vice_captain.name} is not in the team")

    if team.captain == team.vice_captain:
        errors.append("Captain and vice-captain cannot be the same player")

    return errors


def check_no_duplicates(team):
    """A team may not contain the same player twice (Deliverable 1, B1).

    One message is returned for each repeated player, naming that player.
    Identifying by player_id is safe because every team shares the same
    Player objects, built once by load_players().
    """

    errors = []
    seen = set()

    for player in team.players:
        if player.player_id in seen:
            errors.append(f"Player {player.name} ({player.player_id}) is picked twice")
        else:
            seen.add(player.player_id)

    return errors
