# Advanced Python Course - Deliverables

Repository: `pranjal_dugout` · Branch: `main` · Student: Pranjal Dhirani

> Last updated after inspecting all materials and cloning the repository.
> Commit strategy (agreed with student): several descriptive commits per week,
> each week fully tested and pushed before the next week begins. The final
> commit for each week uses the exact requested weekly message. Timestamps are
> never fabricated.

## Week 1

- [x] Read slides and instructions
- [x] Extract deliverables
- [x] Complete all required exercises
- [x] Implement required Python programs
- [x] Test all code (`python main.py`; 37/37 ad-hoc verification checks pass)
- [x] Review deliverables
- [x] Commit Week 1
- [x] Pushed Week 1 (eeb6837..8ad3c58; verified again from a fresh clone)

Verified: 142 players (WK 15, BAT 47, AR 22, BOWL 58); six class teams give
2 legal / 4 illegal; with two added teams the summary is 2 legal / 6 illegal
out of 8; `Dominators` (pranjal) is LEGAL at 99.5 credits with 0.5 left.

Note: the brief asks for commits on at least two different days. All work was
performed in one session, so no commit dates were fabricated.

### Week 1 detailed checklist

Part A - base from class

- [x] `dugout/models.py`: `Player` (`from_row`, `__str__`), `FantasyTeam` (`add_player`, `total_credits`, `count_by_role`, `count_by_franchise`, `set_captain`, `check_rules`, `__str__`), `League` (`add_team`, `find_team`, `legal_teams`, `rank_teams`)
- [x] `dugout/rules.py`: `TEAM_SIZE`, `MAX_CREDITS`, `MAX_FROM_ONE_FRANCHISE`, `ROLE_LIMITS` and five `check_*` functions returning lists of messages
- [x] `dugout/loader.py`: `load_players`, `team_from_row`, `load_team`, `load_teams`
- [x] `main.py`: `show_pool`, `show_team`, `main()` checking all sample teams
- [x] Data moved to repository-root `data/` (players, my_team, sample_teams)

Part B - own work

- [x] B1 `check_no_duplicates(team)` in `rules.py`, called by `check_rules()`
- [x] B2 two new sample teams (duplicate-player team + one other rule), new owners, reported correctly
- [x] B3 own XI (`Dominators`, owner `pranjal`) loaded from `data/my_team.csv`, printed with `show_team`, `Credits left: X` and `LEGAL`/problems
- [x] B4 league table of all teams + own team, cheapest first, with name, owner, credits and verdict

Standards

- [x] Pool counts: 142 players; WK 15, BAT 47, AR 22, BOWL 58
- [x] Six class samples: 2 legal, 4 illegal; with two new teams: 2 legal, 6 illegal of 8
- [x] README.md: description, name, batch, run instructions, sample output
- [x] `.gitignore` excludes caches/venv
- [x] No player data hard-coded in code; limits defined once
- [x] Multiple descriptive commits; push after tests pass

## Week 2

- [x] Read slides and instructions
- [x] Extract deliverables
- [x] Complete all required exercises
- [x] Implement required Python programs
- [x] Test all code (48/48 ad-hoc checks; python main.py and python match_report.py both exit 0)
- [x] Review deliverables
- [x] Commit Week 2
- [x] Pushed Week 2 after fresh-clone checks and screenshot

### Week 2 detailed checklist

Part A

- [x] `dugout/errors.py`: `DugoutError`, `PlayerNotFoundError`, `InvalidTeamError`
- [x] `models.find_player`, `FantasyTeam.validate()`, JSON `to_dict`/`from_dict`
- [x] `loader.py`: CSV + JSON read/write (`read_team_rows`, `save_teams_json`, `load_teams_json`)
- [x] `dugout/matches.py`: `load_match(path)`
- [x] `dugout/api.py`: `/health`, `/players` (+ filters), `/players/{id}` (404), `POST /teams` (201/400/404/422), `/teams/{id}` (404), `GET /teams`
- [x] `main.py` reports all six bad teams from CSV and JSON without crashing
- [x] Data pack copied: `bad_teams.csv`, `bad_teams.json`, `good_teams.json`, `matches/match_01..04.json`

Part B

- [x] B1 own endpoint (choose `GET /franchises` with counts), visible in `/docs`
- [x] B2 two invented illegal teams with exact API replies in `my_bad_teams.md`
- [x] B3 screenshot of /docs showing own endpoint (captured from a fresh clone; docs/week2_docs.png)
- [x] B4 README setup section: venv, `pip install -r requirements.txt`, `uvicorn dugout.api:app`
- [x] `requirements.txt`; `.gitignore` includes `.venv/` and `data/teams.json`

## Week 3

- [x] Read slides and instructions
- [x] Extract deliverables
- [x] Complete all required exercises
- [x] Implement required Python programs
- [x] Test all code (check_points 42/42; check_report all columns and 7 owners; season 6 answers; API 9/9)
- [x] Review deliverables
- [x] Commit Week 3
- [x] Pushed Week 3 after fresh-clone checks and screenshot

### Week 3 detailed checklist

- [x] `dugout/points.py` - 18 scoring functions (batting, bowling, fielding, multipliers, engine)
- [x] `dugout/season.py` - 9 functions; `python -m dugout.season` prints the six Lab 11 answers
- [x] `dugout/report.py` - 6 functions; 21-column `report.csv` with `index=False`
- [x] `GET /teams/{id}/points` endpoint (404 for unknown id)
- [x] Week 3 data pack pushed (matches 05-12, deliveries.csv, worked files, expected points)
- [x] `python check_points.py`: 42 right, 0 wrong, 0 not written
- [x] `python check_report.py`: all columns match, seven owners match
- [x] `requirements.txt` includes numpy, pandas
- [x] `/docs` screenshot of points endpoint (needs user/browser - see notes)

## Week 4

- [x] Read slides and instructions
- [x] Extract deliverables
- [x] Complete all required exercises
- [x] Implement required Python programs
- [x] Test all code
- [x] Review deliverables
- [x] Commit Week 4
- [x] Push Week 4

### Week 4 detailed checklist

- [x] `tests/conftest.py` fixtures provided; 29 named tests with docstrings and real assertions
- [x] `python check_tests.py`: every injected break caught
- [x] `dugout/twist.py`: auto-pick best legal XI by points per credit; two tests prove it
- [x] Twist visible through API (`/teams/{id}/suggest`)
- [x] `README.md` written from the seven-section template, runnable by a stranger
- [x] `AI_NOTES.md`: one line per AI use with what was changed afterwards
- [x] Clean repo: no venv, caches or generated `data/teams.json`
- [x] Full test-run and fresh-clone verification
- [x] Tag `v1.0` and push tags

## Final verification

- [x] Run all checks for Weeks 1-4
- [x] Verify working tree and four weekly pushes
- [x] Confirm commits and tag on the intended GitHub branch
- [x] Final report to student
