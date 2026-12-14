# Dugout

**Advanced Python for AI — LiveX Nano Degree, Batch 3, UMT Lahore**  
Student: **Pranjal Dhirani**

Dugout is a fantasy cricket league engine for the PSL 2026 season. It loads the
142-player pool from a CSV file, builds fantasy teams from player IDs, checks
every team against the league rules, reports problems instead of crashing, reads
real ball-by-ball match files, scores a whole season with NumPy and pandas,
and serves the same data through a FastAPI web API. Week 4 adds the test suite.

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
python check_points.py
python check_report.py
python -m dugout.season
python -m dugout.report
python score.py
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

`check_points.py` and `check_report.py` are the given answer-key checkers.
They report `42 right, 0 wrong, 0 not written yet` and
`Every column matches the reference to 1 decimal place` with all seven owners.
`python -m dugout.season` prints the six season answers; `python -m dugout.report`
builds and prints the 21-column report, saves `report.csv` without an index,
and shows the class leaderboard. `python score.py` scores your own XI.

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
| `GET /teams/{id}/points` | Returns the team's 12-match total, per-match scores and latest-match breakdown, or 404 |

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

## Scoring a season

Week 3 adds `dugout/points.py` (18 scoring functions), `dugout/season.py`
(9 pandas functions) and `dugout/report.py` (6 report functions). The scoring
rules are applied one match at a time: 1 point per run, +1 per four, +2 per six,
the highest milestone bonus only, a -2 duck penalty except for bowlers, 25 per
bowler wicket, +8 for bowled/lbw, 12 per maiden, the highest haul bonus only,
8/12/6 for catches/stumpings/run outs, and a 2x/1.5x captain multiplier applied
exactly once.

`data/deliveries.csv` holds the 7,672 balls of last season. Answers from
`python -m dugout.season`:

```
Most sixes                 Hassan Nawaz, 28
Most dot balls             Shaheen Shah Afridi, 114
Highest-scoring venue      Rawalpindi Cricket Stadium, 364.2 runs per match
Run rate by phase          9.14 powerplay, 8.36 middle, 10.97 death
Fastest (200+ balls)       Hassan Nawaz, 163.52
Most wickets               Shaheen Shah Afridi, 19
```

`python check_points.py` returns 42/42, and `python check_report.py` matches all
21 columns for all 127 players and all seven class owners. The official leaderboard
after match 12 is Bilal, Zainab, Usman, Hamza, Ayesha, Hira and Fatima.

Register a team first with `POST /teams`, then open
`GET /teams/{id}/points` in `/docs` to see its season. The reply contains
`total_points`, a 12-item `per_match` list and the latest match's eleven-player
breakdown. A screenshot from a fresh clone is in
[docs/week3_points.png](docs/week3_points.png). `report.csv` is generated by
`python -m dugout.report` and is ignored by Git.

## Repository layout

```
dugout/
    __init__.py     marks the package
    errors.py       DugoutError, PlayerNotFoundError, InvalidTeamError
    models.py       Player, FantasyTeam, League and find_player
    rules.py        league limits and the rule checks
    loader.py       CSV and JSON readers and writers
    matches.py      ball-by-ball match readers
    tally.py        given match tallies as NumPy arrays
    points.py       18 scoring functions and the team engine
    season.py       9 pandas questions about last season
    report.py       season report and class leaderboard
    api.py          the FastAPI application
data/
    players.csv     142 PSL 2026 players
    my_team.csv     your own XI (Dominators)
    sample_teams.csv six class teams plus two test teams
    bad_teams.csv   six illegal teams for the CSV tests
    bad_teams.json  the same six teams as API requests
    good_teams.json three legal teams for the API
    class_teams.csv the seven class teams for the leaderboard
    deliveries.csv  7,672 balls from last season
    worked_innings.csv / worked_spells.csv and their keys
    expected_points.csv / reference_report.csv / leaderboard_after_match12.csv
    matches/        twelve real ball-by-ball match files
docs/
    week2_docs.png  screenshot of the API documentation
    week3_points.png screenshot of the points endpoint
main.py             loads the data and prints the reports
match_report.py     prints a scorecard from one match file
call_api.py         calls the API with requests
check_points.py     given 42-check scoring key
check_report.py     given report and leaderboard checker
score.py            given runner for your own team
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
