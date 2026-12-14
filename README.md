# Dugout

Dugout is a fantasy-cricket engine for the class PSL league: it validates XIs,
scores real ball-by-ball matches with the course's frozen rules, and answers
season questions with pandas. A teammate can register a team, see its points,
and ask the auto-pick twist to suggest a stronger legal XI.

## Setup

Python 3.11 or newer. From a fresh clone:

```bash
git clone --branch v1.0 https://github.com/pranjaldhirani7/pranjal_dugout.git
cd pranjal_dugout
python -m venv .venv
.venv\Scripts\activate        # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Every command below is run from the repository root, the folder that holds
`dugout/`, `data/` and `main.py`.

## Run it

```bash
python main.py
```

It prints the player counts, the sample teams and the rule report. The counts
are 142 players: WK 15, BAT 47, AR 22, BOWL 58. Each sample team is marked
legal or is listed with the exact rule it breaks.

```bash
python -m dugout.season
```

It prints the six Lab 11 answers: Hassan Nawaz 28 sixes, Shaheen Shah Afridi
114 dot balls, Rawalpindi 364.2 runs per match, phase rates 9.14/8.36/10.97,
Hassan Nawaz 163.52 strike rate, and Shaheen Shah Afridi 19 wickets.
`python check_points.py` reports 42/42 and `python check_report.py` matches all
21 report columns and all seven owners.

Start the web API with:

```bash
python -m uvicorn dugout.api:app --reload
```

Open http://127.0.0.1:8000/docs. You should see the interactive Dugout API
with `/health`, `/players`, `/franchises`, `/teams`, `/teams/{id}/points` and
`/teams/{id}/suggest`. Screenshots of the docs and the points endpoint are in
`docs/week2_docs.png` and `docs/week3_points.png`.

## The API

These two calls were made against the running server. `GET /health`:

```json
{
  "status": "ok",
  "players": 142,
  "teams": 0
}
```

`GET /franchises`:

```json
{
  "count": 8,
  "franchises": [
    {"franchise": "Hyderabad Kingsmen", "players": 18},
    {"franchise": "Islamabad United", "players": 16},
    {"franchise": "Karachi Kings", "players": 18},
    {"franchise": "Lahore Qalandars", "players": 18},
    {"franchise": "Multan Sultans", "players": 15},
    {"franchise": "Peshawar Zalmi", "players": 16},
    {"franchise": "Quetta Gladiators", "players": 20},
    {"franchise": "Rawalpindiz", "players": 21}
  ]
}
```

To score a team, first POST the first object from `data/good_teams.json` to
`/teams` in `/docs`; the reply includes its new `team_id`. Then call
`GET /teams/{id}/points`. A registered Lahore Lions team returns
`total_points: 1359.5`, a 12-item `per_match` list and an eleven-player latest
match breakdown.

## Tests

```bash
pytest -q tests
```

29 written tests pass. `python check_tests.py` breaks four rules one at a time
and reports that all four were caught; no test file is left changed.

## The twist

The twist is auto-pick. It scores every player in the 12 released matches with
the same fantasy engine, divides by credits to get points per credit, then
fills the required role slots (1 WK, 3 BAT, 1 AR, 3 BOWL) with the best value
still available. The remaining three places go to the best value players that
keep every role maximum, the seven-from-one-franchise limit and the 100 credit
budget intact. The two highest scorers in the XI become captain and
vice-captain, so their multipliers are applied to the players who earned them.
It is a greedy method, not a proven optimum, and it intentionally leaves 15
credits unspent.

See it in `/docs` by posting a team, then calling
`GET /teams/{team_id}/suggest` with the id you got back. Against the registered
Lahore Lions team, the key fields of the reply are:

```json
{
  "method": "greedy by season points per credit",
  "player_ids": ["P035", "P025", "P073", "P075", "P077", "P046", "P114", "P018", "P076", "P106", "P043"],
  "captain": "P106",
  "vice_captain": "P046",
  "credits_used": 85.0,
  "credits_left": 15.0,
  "season_points": 2734.0,
  "legal": true,
  "problems": [],
  "registered_team": {
    "team_name": "Lahore Lions",
    "owner": "Ayesha",
    "total_points": 1359.5
  },
  "improvement": 1374.5
}
```

The two tests in `tests/test_twist.py` prove the XI passes `check_rules()` and
beats the hand-picked Week 1 team.

## Data

Ball-by-ball match data comes from [Cricsheet](https://cricsheet.org), used
under their terms; the week 3 and 4 course data packs supply the CSV and JSON
files in `data/`. `data/deliveries.csv` holds last season's 7,672 balls, and
`data/matches/match_01.json` through `match_12.json` hold the 12 released
matches of this season. The generated `report.csv` and any `data/teams.json`
written by tests are ignored by Git.

Known gap: a classmate has not yet opened and signed the stranger-test issue
on this repository. Everything else in Deliverable 4 has been run from a fresh
clone at tag `v1.0`.
