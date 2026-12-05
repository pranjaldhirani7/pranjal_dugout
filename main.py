class Player:
    """One real cricketer in the PSL player list."""


    def __init__(self, player_id, name, franchise, role, credits):
        self.player_id = player_id
        self.name = name
        self.franchise = franchise
        self.role = role          # WK, BAT, AR and BOWL
        self.credits = credits    #price in the fantasy game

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

babar = Player("P098", "Babar azam", "Peshawar zalmi", "BAT", 10.5)
shaheen = Player("P058", "Shaheen afridi", "lahore qalandars", "BOWL", 10.5)
rizwan = Player("P978", "Mohammad rizwan", "Rawal pindis", "WK", 10.5)
shahdab = Player("P034", "Shahdab Khan", "Islamabad United", "AR", 10.5)
fakhar = Player("P067", "Fakhar Zaman", "Lahore Qalandars", "BAT", 10.5)
abrar = Player("P934", "Abrar Ahmed", "Quetta Gladiators", "BOWL", 10.5)
shahid = Player("P937", "Shahid Afridi", "Lahori Qalandars", "AR", 10.5)
wasim= Player("P056", "Wasim Akram", "Islamabad United", "BOWL", 10.5)
shoaib= Player("P874", "Shoaib Akhtar", "Rawal Pindis", "BOWL", 10.5)
yousuf = Player("P454", "Mohammad Yousuf", "Multans Sultans", "BAT", 10.5)
virat= Player("P093", "Virat Kohli", "Quetta Gladiators", "BAT", 10.5)

for player in [babar, shaheen, rizwan, shahdab, fakhar, abrar, shahid, wasim, shoaib, yousuf, virat]:
    print(player)


team = FantasyTeam("ThunderXI", "pranjal")
team.add_player(babar)
team.add_player(shaheen)
team.add_player(rizwan)
team.add_player(shahdab)
team.add_player(fakhar)
team.add_player(abrar)
team.add_player(shahid)
team.add_player(wasim)
team.add_player(shoaib)

team.set_captain(babar, shaheen)

print(team)
print("Roles:", team.count_by_role())
print("Captain:", team.captain)
print("Vice-captain:", team.vice_captain)