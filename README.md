# Advanced Python Course

**LiveX Artificial Intelligence — Dugout fantasy-cricket project**

Dugout is a complete four-week course project: a Python fantasy-cricket engine
that validates teams, reads real ball-by-ball match files, scores players with
NumPy, analyses a season with pandas, serves the results through FastAPI, and
proves its rules with pytest. This repository is the finished student portfolio
for the Advanced Python course, with the original weekly commit history
preserved.

## Technologies Used

- Python 3.11 or newer; verified on Python 3.14
- NumPy 2.4.6 and pandas 3.1.2 for scoring and season analysis
- FastAPI 0.168.0 and Uvicorn 0.57.0 for the web API
- pytest 9.2.0 and httpx 0.28.1 for tests and `TestClient`
- requests 2.34.2 for the API client script
- CSV and JSON course data packs, with ball-by-ball data credited to Cricsheet
- Git and GitHub for the chronological weekly submission history

## Week 1 — Data modelling and team rules

Week 1 built the core objects and the rule checker:

- `dugout/models.py`: `Player`, `FantasyTeam`, `League` and `find_player`
- `dugout/rules.py`: the 11-player, 100-credit, role, franchise, captain and
  duplicate rules
- `dugout/loader.py` and `dugout/errors.py`: CSV loading and precise refusals
- `main.py`: prints the player pool and reports which sample teams are legal

The pool contains 142 players: 15 WK, 47 BAT, 22 AR and 58 BOWL. Running
`python main.py` reports two legal and six illegal sample teams. My own XI is
stored in `data/my_team.csv`.

## Week 2 — Match reports and the web API

Week 2 added real match files, a match-scorecard runner and a FastAPI service:

- `dugout/matches.py`: reads ball-by-ball JSON match files
- `dugout/api.py`: `/health`, `/players`, `/franchises`, `/teams`,
  `/teams/{id}` and `POST /teams`
- `match_report.py`: prints the scorecard for any match file
- `call_api.py`: calls the running API with `requests`
- `my_bad_teams.md`: two invented illegal teams and their exact API replies

Legal teams register with `201`; illegal teams return `400` with the broken
rule named; unknown player or team ids return `404`. The interactive API
screenshot is in `docs/week2_docs.png`.

## Week 3 — NumPy scoring and pandas season report

Week 3 turned the match data into fantasy points and season answers:

- `dugout/tally.py` is the given match-tally helper
- `dugout/points.py` contains 18 scoring functions and the team engine
- `dugout/season.py` contains 9 pandas questions about last season
- `dugout/report.py` builds the 21-column report and class leaderboard
- `check_points.py` reports 42/42; `check_report.py` matches all 21 columns and
  all seven class owners

`python -m dugout.season` prints the six Lab 11 answers: Hassan Nawaz with 28
sixes, Shaheen Shah Afridi with 114 dot balls, Rawalpindi at 364.2 runs per
match, phase rates 9.14/8.36/10.97, Hassan Nawaz at 163.52 strike rate and
Shaheen Shah Afridi with 19 wickets.

Week 3 also added `GET /teams/{id}/points`. A registered Lahore Lions team
returns `total_points: 1359.5`, a 12-match breakdown and the latest match by
player. The screenshot is in `docs/week3_points.png`.

## Week 4 — Tests, twist and documentation

Week 4 made the project defensible and reviewable:

- `tests/` holds 29 named tests: scoring, team rules, JSON round trips, API and
  the twist
- `check_tests.py` breaks four rules one at a time; all four are caught
- `dugout/twist.py` implements the auto-pick: best legal XI by points per
  credit, exposed through `GET /teams/{id}/suggest`
- `AI_NOTES.md` records where AI was used and what changed afterwards
- `README_TEMPLATE.md` is the given Week 4 template

The auto-pick selects eleven legal players for 85.0 credits and scores 2734.0
against the registered team's 1359.5 baseline. The two twist tests prove the XI
passes the league checker and beats the hand-picked Week 1 team.

## Repository Folder Structure

```text
pranjal_dugout/
├── README.md                     this teacher-facing overview
├── README_TEMPLATE.md            given Week 4 template
├── TODO.md                       deliverable checklist
├── AI_NOTES.md                   AI usage record
├── requirements.txt              pinned dependencies
├── .gitignore                    caches, venvs and generated outputs
├── main.py                       Week 1 runner
├── match_report.py               Week 2 scorecard runner
├── call_api.py                   Week 2 API client
├── score.py                      Week 3 scoring runner
├── check_points.py               Week 3 given scoring checker
├── check_report.py               Week 3 given report checker
├── check_tests.py                Week 4 mutation checker
├── my_bad_teams.md               Week 2 invented illegal teams
├── dugout/
│   ├── __init__.py
│   ├── errors.py                 Week 1/2 exceptions
│   ├── models.py                 Week 1 data classes
│   ├── rules.py                  Week 1 league rules
│   ├── loader.py                 CSV and JSON loading
│   ├── matches.py                Week 2 match readers
│   ├── api.py                    Weeks 2–4 FastAPI app
│   ├── tally.py                  Week 3 given tally helper
│   ├── points.py                 Week 3 NumPy scoring engine
│   ├── season.py                 Week 3 pandas questions
│   ├── report.py                 Week 3 report and leaderboard
│   └── twist.py                  Week 4 auto-pick twist
├── data/
│   ├── players.csv               142-player pool
│   ├── my_team.csv               Week 1 own XI
│   ├── sample_teams.csv          Week 1 legal and illegal samples
│   ├── bad_teams.csv/.json       Week 2 illegal examples
│   ├── good_teams.json           legal API request bodies
│   ├── class_teams.csv           Week 3 class leaderboard teams
│   ├── deliveries.csv            last season, 7,672 balls
│   ├── worked_*.csv              Week 3 worked examples and keys
│   ├── expected_points.csv       Week 3 scoring answer key
│   ├── reference_report.csv      Week 3 report answer key
│   ├── leaderboard_after_match12.csv
│   └── matches/                  match_01.json … match_12.json
├── docs/
│   ├── week2_docs.png            Week 2 API docs screenshot
│   └── week3_points.png          Week 3 points endpoint screenshot
└── tests/
    ├── conftest.py               given fixtures
    ├── test_scoring.py           scoring rules
    ├── test_team_rules.py        league rules
    ├── test_json.py              save/load round trip
    ├── test_api.py               FastAPI TestClient
    └── test_twist.py             auto-pick proof
```

## Setup and Dependencies

From the repository root, using Python 3.11 or newer:

```bash
python -m venv .venv
.venv\Scripts\activate        # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

`requirements.txt` pins FastAPI, Uvicorn, requests, httpx, NumPy, pandas and
pytest. Older `.venv/` folders, bytecode, test caches, local environment files
and generated outputs are excluded by `.gitignore`.

## Running the Programs

All commands are run from the repository root.

| Command | What it shows |
|---|---|
| `python main.py` | Week 1 player counts and team rule report |
| `python match_report.py` | Week 2 scorecard from a match file |
| `python call_api.py` | Week 2 request to a running API |
| `python check_points.py` | Week 3 scoring key: 42 right, 0 wrong |
| `python check_report.py` | Week 3 report columns and seven owners |
| `python -m dugout.season` | Week 3 six season answers |
| `python -m dugout.report` | Week 3 report plus class leaderboard |
| `python score.py` | Week 3 score for my own XI |
| `pytest -q tests` | Week 4 suite: 29 passing tests |
| `python check_tests.py` | Week 4 proof that four rule breaks are caught |

Start the API with:

```bash
python -m uvicorn dugout.api:app --reload
```

Then open <http://127.0.0.1:8000/docs>. Two easy calls are `GET /health`:

```json
{
  "status": "ok",
  "players": 142,
  "teams": 0
}
```

and `GET /franchises`, which returns eight franchises totalling 142 players.
To try scoring, post the first object from `data/good_teams.json` to `/teams`,
then call `GET /teams/{id}/points`. The Week 4 twist is visible at
`GET /teams/{id}/suggest` with the same id.

## Commit History

The original chronological weekly commits are preserved, ending with
`Complete Week 1 Advanced Python deliverables`, `Complete Week 2 Advanced
Python deliverables`, `Complete Week 3 Advanced Python deliverables` and
`Complete Week 4 Advanced Python deliverables`. Tag `v1.0` marks the completed
submission; this cleanup adds one later commit and does not rewrite history.

Known gap: a classmate has not yet opened and signed the stranger-test issue on
this repository. Everything else has been run from a fresh clone at tag `v1.0`.
