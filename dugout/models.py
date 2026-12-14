"""Core data classes for Dugout: Player, FantasyTeam and League."""

from dugout.errors import InvalidTeamError, PlayerNotFoundError
from dugout.rules import (
    check_budget,
    check_captains,
    check_franchise_limit,
    check_no_duplicates,
    check_players_count,
    check_roles,
    MAX_CREDITS,
)


def find_player(players, player_id):
    """Return the Player with this id, or raise PlayerNotFoundError."""

    if player_id not in players:
        raise PlayerNotFoundError(player_id)
    return players[player_id]


class Player:
    """One real cricketer in the PSL player list."""

    def __init__(self, player_id, name, franchise, role, credits):
        self.player_id = player_id
        self.name = name
        self.franchise = franchise
        self.role = role  # one of "WK", "BAT", "AR", "BOWL"
        self.credits = credits

    @classmethod
    def from_row(cls, row):
        """Create a Player from one row (a dict) of the players CSV file."""

        return cls(
            row["player_id"],
            row["name"],
            row["franchise"],
            row["role"],
            float(row["credits"]),  # CSV values are text, so convert to a number
        )

    def to_dict(self):
        """Return this player as a dict, ready to be turned into JSON."""

        return {
            "player_id": self.player_id,
            "name": self.name,
            "franchise": self.franchise,
            "role": self.role,
            "credits": self.credits,
        }

    def __str__(self):
        return f"{self.name} ({self.franchise}, {self.role}, {self.credits} cr)"

    def __repr__(self):
        return f"Player({self.player_id!r}, {self.name!r})"

    def is_bowler(self):
        """Return True when this player's role is BOWL."""

        return self.role == "BOWL"

    def can_afford(self, budget):
        """Return True when this player costs no more than budget."""

        return self.credits <= budget


class FantasyTeam:
    """A fantasy XI picked by one person."""

    def __init__(self, team_name, owner):
        self.team_name = team_name
        self.owner = owner
        self.players = []
        self.captain = None
        self.vice_captain = None

    def add_player(self, player):
        self.players.append(player)

    def set_captain(self, captain, vice_captain):
        self.captain = captain
        self.vice_captain = vice_captain

    def total_credits(self):
        """Return the combined credit cost of every player in the team."""

        total = 0
        for player in self.players:
            total = total + player.credits
        return total

    def count_by_role(self):
        """Return a dict such as {"WK": 1, "BAT": 4, "AR": 2, "BOWL": 4}."""

        counts = {"WK": 0, "BAT": 0, "AR": 0, "BOWL": 0}
        for player in self.players:
            counts[player.role] = counts[player.role] + 1
        return counts

    def count_by_franchise(self):
        """Return a dict of franchise name -> number of players from it."""

        counts = {}
        for player in self.players:
            # .get(key, 0) gives 0 the first time we see a franchise
            counts[player.franchise] = counts.get(player.franchise, 0) + 1
        return counts

    def check_rules(self):
        """Return a list of rule violations. An empty list means the team is legal."""

        errors = []
        errors.extend(check_players_count(self))
        errors.extend(check_budget(self))
        errors.extend(check_franchise_limit(self))
        errors.extend(check_roles(self))
        errors.extend(check_captains(self))
        errors.extend(check_no_duplicates(self))
        return errors

    def validate(self):
        """Raise InvalidTeamError if the team breaks any rule."""

        problems = self.check_rules()
        if problems:
            raise InvalidTeamError(self.team_name, problems)

    def to_dict(self):
        """Return this team as a dict of plain values, ready to save as JSON.

        Only player ids are saved: names, roles and credits already live in
        players.csv, so there is a single source of truth for each fact.
        """

        return {
            "team_name": self.team_name,
            "owner": self.owner,
            "player_ids": [player.player_id for player in self.players],
            "captain": self.captain.player_id if self.captain else None,
            "vice_captain": self.vice_captain.player_id if self.vice_captain else None,
        }

    @classmethod
    def from_dict(cls, data, players):
        """Build a FantasyTeam from a dict such as to_dict() produces."""

        team = cls(data["team_name"], data["owner"])
        for player_id in data["player_ids"]:
            team.add_player(find_player(players, player_id))

        # .get() returns None for a team saved without captains
        captain_id = data.get("captain")
        vice_captain_id = data.get("vice_captain")
        if captain_id and vice_captain_id:
            team.set_captain(
                find_player(players, captain_id),
                find_player(players, vice_captain_id),
            )
        return team

    def most_expensive(self):
        """Return the player with the highest credits, or None for an empty team."""

        if not self.players:
            return None
        return max(self.players, key=lambda player: player.credits)

    def remaining_budget(self):
        """Return how many of the MAX_CREDITS budget are still unused."""

        return MAX_CREDITS - self.total_credits()

    def __str__(self):
        size = len(self.players)
        cost = self.total_credits()
        return f"{self.team_name} (owner: {self.owner}, {size} players, {cost} cr)"

    def __repr__(self):
        return f"FantasyTeam({self.team_name!r}, {self.owner!r})"


class League:
    """A collection of FantasyTeams, with methods to look up and rank them."""

    def __init__(self, name):
        self.name = name
        self.teams = {}  # owner name -> FantasyTeam

    def add_team(self, team):
        self.teams[team.owner] = team

    def find_team(self, owner):
        """Return the FantasyTeam for the given owner, or None if not found."""

        return self.teams.get(owner)

    def legal_teams(self):
        """Return a list of the teams that break no rules."""

        return [team for team in self.teams.values() if not team.check_rules()]

    def rank_teams(self):
        """Return a list of teams sorted by total credits (lowest first)."""

        # self.teams is a dict, so sort its values (the teams), not its keys
        return sorted(self.teams.values(), key=lambda team: team.total_credits())

    def rank_teams_most_expensive(self):
        """Return a list of teams sorted by total credits (highest first)."""

        return sorted(
            self.teams.values(),
            key=lambda team: team.total_credits(),
            reverse=True,
        )
