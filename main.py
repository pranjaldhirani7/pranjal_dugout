"""Dugout: load the PSL player pool and check which fantasy teams are legal."""

from dugout.loader import load_players, load_team, load_teams
from dugout.models import League
from dugout.rules import MAX_CREDITS


def show_pool(players):
    """Print how many players there are per franchise and per role."""

    by_franchise = {}
    by_role = {}

    for player in players.values():
        # .get(key, 0) gives 0 the first time we see a key, then we add 1
        by_franchise[player.franchise] = by_franchise.get(player.franchise, 0) + 1
        by_role[player.role] = by_role.get(player.role, 0) + 1

    print("Players by franchise:")
    for franchise in sorted(by_franchise):
        print(f"  {franchise}: {by_franchise[franchise]}")

    print("Players by role:")
    for role in sorted(by_role):
        print(f"  {role}: {by_role[role]}")


def show_team(team):
    """Print a team's players, cost and captains."""

    print(f"\nTeam {team.team_name} by {team.owner}:")
    for player in team.players:
        print(f"  {player}")
    print(f"Total credits: {team.total_credits()}")
    print(f"Captain: {team.captain.name}, Vice-captain: {team.vice_captain.name}")


def show_verdict(team):
    """Print LEGAL, or each rule the team breaks."""

    errors = team.check_rules()
    if errors:
        print("ILLEGAL:")
        for error in errors:
            print(f"  - {error}")
    else:
        print("LEGAL")
    return errors


def show_league_table(league):
    """Print every team, cheapest first, with its credits and verdict."""

    print(f"\n{league.name} league table (cheapest first):")
    for team in league.rank_teams():
        verdict = "LEGAL" if not team.check_rules() else "ILLEGAL"
        print(
            f"  {team.team_name:<18} {team.owner:<8} "
            f"{team.total_credits():>5}   {verdict}"
        )


def main():
    players = load_players("data/players.csv")
    show_pool(players)

    teams = load_teams("data/sample_teams.csv", players)
    legal = []
    illegal = []

    for team in teams:
        show_team(team)
        errors = show_verdict(team)
        if errors:
            illegal.append(team)
        else:
            legal.append(team)

    print(f"\nSummary: {len(legal)} legal, {len(illegal)} illegal out of {len(teams)} teams")
    print("Legal teams:")
    for team in legal:
        print(f"  {team.team_name}")
    print("Illegal teams:")
    for team in illegal:
        print(f"  {team.team_name}")

    # Deliverable 1, B3: our own XI, its unused budget and its verdict
    own_team = load_team("data/my_team.csv", players)
    show_team(own_team)
    print(f"Credits left: {MAX_CREDITS - own_team.total_credits()}")
    show_verdict(own_team)

    # Deliverable 1, B4: one table containing the sample teams and our own XI
    league = League("Dugout")
    for team in teams:
        league.add_team(team)
    league.add_team(own_team)
    show_league_table(league)


# Only run when this file is executed directly, not when it is imported
if __name__ == "__main__":
    main()
