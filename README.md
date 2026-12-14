# Dugout

**Advanced Python for AI — LiveX Nano Degree, Batch 3, UMT Lahore**  
Student: **Pranjal Dhirani**

Dugout is a fantasy cricket league engine for the PSL 2026 season. It loads the
142-player pool from a CSV file, builds fantasy teams from player IDs, checks
every team against the league rules, reports problems instead of crashing, reads
real ball-by-ball match files, and serves the same data through a FastAPI web
API. Later weeks add a scoring engine and a test suite.

## Set up the environment

Work from the repository root. You need Python 3.10 or newer.

```bash
python -m venv .venv
```

Activate the environment. On Windows PowerShell:

```powershell
.venv\Scripts\activate
```

On macOS or Linux:

```bash
source .venv/bin/activate
```

Install the pinned packages:

```bash
python -m pip install -r requirements.txt
```

The `.venv` folder is ignored by Git. Never commit it.

## Run the reports

No third-party packages are needed for the Week 1 and match reports. From the
repository root:

```bash
python main.py
python match_report.py
python match_report.py data/matches/match_02.json
```

`main.py` prints the player pool, every team in `data/sample_teams.csv` with its
verdict, the budget left for your own `Dominators` team, the league table, and
the six teams in `bad_teams.csv` and `bad_teams.json` being refused cleanly.
Example of the league table:

```
Dugout league table (cheapest first):
  Ten Men            Fatima    84.5   ILLEGAL
  Bowling Machine    Usman     87.5   ILLEGAL
  Gully Strikers     Bilal     97.5   LEGAL
  Copy Cats          Priya     98.0   ILLEGAL
  Qalandar Fans      Zainab    98.5   ILLEGAL
  Dominators         pranjal   99.5   LEGAL
  Lahore Lions       Ayesha   100.0   LEGAL
  Over Budget XI     Ravi     102.0   ILLEGAL
  Big Spenders       Hamza    112.0   ILLEGAL
```

`match_report.py` reads a real Cricsheet match. With the default match it prints:

```
Lahore Qalandars v Hyderabad Kingsmen
2026-03-26, Gaddafi Stadium, Lahore
  Lahore Qalandars: 199
  Hyderabad Kingsmen: 130
Winner: Lahore Qalandars by 69 runs

Leading scorers
  Fakhar Zaman            53 off  38 balls   4s: 10   6s:  0
  Haseebullah Khan        40 off  28 balls   4s:  3   6s:  1
```

A batter's runs are taken from `runs["batter"]`, not `runs["total"]`: byes,
leg byes and wides are not the batter's work.

## Start the API

With the environment activated and the packages installed:

```bash
uvicorn dugout.api:app --reload
```

Then open <http://127.0.0.1:8000/docs>. The interactive documentation lists
these endpoints:

| Endpoint | What it does |
| --- | --- |
| `GET /health` | Reports `status`, the 142 loaded players and the registered team count |
| `GET /players` | Returns all players; use `?role=BOWL` and/or `?franchise=Karachi Kings` |
| `GET /players/{id}` | Returns one player, or 404 with a message for an unknown id |
| `GET /franchises` | **My own endpoint**: returns each franchise and its player count |
| `POST /teams` | Registers a legal team (201); refuses a bad rule (400), unknown player (404) or wrong body shape (422) |
| `GET /teams` | Lists the registered teams with their credits used |
| `GET /teams/{id}` | Returns one team with credits used and left, or 404 |

For example, `GET /players?role=BOWL&franchise=Karachi Kings` returns 9 players,
and `GET /franchises` returns 8 franchises whose counts add up to 142.

To register a team, send the shape used in `data/good_teams.json`:

```json
{
  "team_name": "Lahore Lions",
  "owner": "Ayesha",
  "player_ids": ["P122", "P089", "P056", "P075", "P039", "P065",
                 "P012", "P068", "P114", "P101", "P015"],
  "captain": "P089",
  "vice_captain": "P068"
}
```

A legal POST returns 201, a new `team_id`, credits used and credits left. The
team is saved to `data/teams.json` and is still there after the server restarts.
That file is generated data and is ignored by Git. Two legal teams and all six
bad teams can be tried straight from `data/good_teams.json` and
`data/bad_teams.json`. My two invented illegal teams and their exact replies are
written up in [my_bad_teams.md](my_bad_teams.md).

A screenshot of `/docs`, taken from a fresh clone, is in
[docs/week2_docs.png](docs/week2_docs.png). It shows the `/franchises` endpoint.

While the server is running, another program can call it:

```bash
python call_api.py
```

## Repository layout

```
dugout/
    __init__.py     marks the package
    errors.py       DugoutError, PlayerNotFoundError, InvalidTeamError
    models.py       Player, FantasyTeam, League and find_player
    rules.py        league limits and the rule checks
    loader.py       CSV and JSON readers and writers
    matches.py      ball-by-ball match readers
    api.py          the FastAPI application
data/
    players.csv     142 PSL 2026 players
    my_team.csv     your own XI (Dominators)
    sample_teams.csv six class teams plus two test teams
    bad_teams.csv   six illegal teams for the CSV tests
    bad_teams.json  the same six teams as API requests
    good_teams.json three legal teams for the API
    matches/        four real ball-by-ball match files
docs/
    week2_docs.png  screenshot of the API documentation
main.py             loads the data and prints the reports
match_report.py     prints a scorecard from one match file
call_api.py         calls the API with requests
my_bad_teams.md     two invented illegal teams and their exact replies
requirements.txt    pinned packages for a fresh install
TODO.md             deliverable checklist
```

## League rules

Exactly 11 players, at most 100 credits, at most 7 from one franchise, 1–2
wicket-keepers, 3–5 batters, 1–3 all-rounders, 3–5 bowlers, two different
captains chosen from the XI, and no player picked twice. The API names the rule
that was broken instead of returning a traceback.

## Data source

Player and match data come from [Cricsheet](https://cricsheet.org), used under
the Open Data Commons Attribution License.
