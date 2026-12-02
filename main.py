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

babar = Player("P098", "Babar azam", "Peshawar zalmi", "BAT", 10.9)
shaheen = Player("P058", "Shaheen afridi", "lahore qalandars", "BOWL", 10.9)
rizwan = Player("P978", "Mohammad rizwan", "Rawal pindis", "WK", 10.9)
shahdab = Player("P034", "Shahdab Khan", "Islamabad United", "AR", 10.9)
fakhar = Player("P067", "Fakhar Zaman", "Lahore Qalandars", "BAT", 10.9)
abrar = Player("P934", "Abrar Ahmed", "Quetta Gladiators", "BOWL", 10.9)

for player in [babar, shaheen, rizwan, shahdab, fakhar, abrar]:
    print(player)