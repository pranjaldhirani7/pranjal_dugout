import csv

from pranjal_dugout.models import Player, FantasyTeam

def load_players(path):

    players = {}

    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            player = Player.from_row(row)
            players[player.player_id] = player

    return players

def team_from_row(row, players):
    team = FantasyTeam(row["team_name"], row["owner"])

    for player_id in row["players"].split(";"):
        team.add_player(players[player_id.strip()])

    team.set_captain(players[row["captain"]], players[row["vice_captain"]])

    return team    

def load_teams(path, players):

    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            team = team_from_row(row, players)
            yield team        
            