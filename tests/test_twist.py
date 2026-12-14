"""Two tests on your own twist. YOURS TO WRITE, and Deliverable 4 requires them.

Whichever twist you picked, the two tests have the same shape:

    one test that it obeys the league rules
    one test that the number it produces is better than doing nothing

    Auto-pick        the XI it suggests passes check_rules(), and it scores
                     more than the XI you picked by hand in week 1
    Price moves      the new credits are still positive and the squad still
                     fits the budget, and a player who scored heavily last
                     week got dearer
    Form predictor   it returns a number for a player who has played, and
                     its average error is smaller than always predicting zero

Avoid `assert result is not None`. That passes for any function that returns
anything, including a wrong answer, and check_tests.py will tell you so.

Session 14 and Session 15.
"""

from dugout.matches import load_match
from dugout.models import FantasyTeam, find_player
from dugout.points import team_season_points
from dugout.tally import player_roles
from dugout.twist import suggest


def suggested_team(players):
    """Build the answer and the same XI as a FantasyTeam for independent checks."""

    matches = [load_match(f"data/matches/match_{number:02d}.json") for number in range(1, 13)]
    roles = player_roles(players)
    answer = suggest(players, matches, roles)

    team = FantasyTeam(answer["team_name"], answer["owner"])
    for player_id in answer["player_ids"]:
        team.add_player(find_player(players, player_id))
    team.set_captain(
        find_player(players, answer["captain"]),
        find_player(players, answer["vice_captain"]),
    )
    return answer, team, matches, roles


def test_my_twist_obeys_the_rules(players):
    """The league's own checker is the judge, not your opinion of the answer."""

    answer, team, _, _ = suggested_team(players)
    assert answer["legal"] is True
    assert answer["problems"] == []
    assert team.check_rules() == []
    assert len(team.players) == 11
    assert answer["credits_used"] <= 100


def test_my_twist_is_better_than_doing_nothing(players, legal_team):
    """Compare it with the obvious baseline. If it cannot win, it does nothing."""

    answer, auto_pick, matches, roles = suggested_team(players)
    auto_points = team_season_points(auto_pick, matches, roles)["total"]
    week_one_points = team_season_points(legal_team, matches, roles)["total"]

    assert answer["season_points"] == auto_points
    assert auto_points > week_one_points
