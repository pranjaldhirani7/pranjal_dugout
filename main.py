"""Session 2 checkpoint: Player and FantasyTeam, with one XI typed in by hand."""


class Player:
    """One real cricketer in the PSL player list."""

    def __init__(self, player_id, name, franchise, role, credits):
        self.player_id = player_id
        self.name = name
        self.franchise = franchise
        self.role = role
        self.credits = credits

    def __str__(self):
        return f"{self.name} ({self.franchise}, {self.role}, {self.credits} cr)"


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

    def total_credits(self):
        total = 0
        for player in self.players:
            total = total + player.credits
        return total

    def count_by_role(self):
        counts = {"WK": 0, "BAT": 0, "AR": 0, "BOWL": 0}
        for player in self.players:
            counts[player.role] = counts[player.role] + 1
        return counts

    def set_captain(self, captain, vice_captain):
        self.captain = captain
        self.vice_captain = vice_captain

    def __str__(self):
        size = len(self.players)
        cost = self.total_credits()
        return f"{self.team_name} (owner: {self.owner}, {size} players, {cost} cr)"


team = FantasyTeam("Dugout Demo XI", "Pranjal")
virat = Player("P086", "Virat Kohli", "Peshawar Zalmi", "WK", 8.0)
fakhar = Player("P056", "Fakhar Zaman", "Lahore Qalandars", "BAT", 8.5)
rohit = Player("P075", "Rohit Sharma", "Multan Sultans", "BAT", 7.5)
ms = Player("P106", "MS Dhoni", "Quetta Gladiators", "BAT", 9.5)
jasprit = Player("P054", "Jasprit Bumrah", "Lahore Qalandars", "BAT", 8.5)
hardik = Player("P012", "Hardik Pandya", "Hyderabad Kingsmen", "AR", 10.5)
shubman = Player("P064", "Shubman Gill", "Lahore Qalandars", "AR", 9.0)
hasan = Player("P046", "Hasan Ali", "Karachi Kings", "BOWL", 10.0)
babar = Player("P113", "Babar Azam", "Quetta Gladiators", "BOWL", 9.5)
shaheen = Player("P070", "Shaheen Shah Afridi", "Lahore Qalandars", "BOWL", 9.5)
naseem = Player("P133", "Naseem Shah", "Rawalpindiz", "BOWL", 6.5)

for player in [virat, fakhar, rohit, ms, jasprit, hardik, shubman, hasan, babar, shaheen, naseem]:
    team.add_player(player)
team.set_captain(babar, hasan)

print(team)
print("Roles:", team.count_by_role())
print("Captain:", team.captain)
print("Vice-captain:", team.vice_captain)