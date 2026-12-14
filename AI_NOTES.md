# AI notes

Where AI was used in this project, and what I changed afterwards.

| What | Tool | What I changed afterwards |
| --- | --- | --- |
| Week 1 `Player`, `FantasyTeam` and CSV loading | OpenCode AI assistant | Checked every rule against the Week 1 brief; kept ids as the single source of truth and rewrote the refusal messages to name the exact broken rule. |
| Week 2 FastAPI routes and error handling | OpenCode AI assistant | Replaced guessed request fields with the actual `TeamIn` model, added 400/404 replies, and verified them from a fresh clone. |
| Week 2 invented illegal teams | OpenCode AI assistant | Compared each API reply with `my_bad_teams.md` and corrected the wording to match the real `InvalidTeamError` output. |
| Week 3 NumPy scoring engine | OpenCode AI assistant | Used `check_points.py` after each group of functions; kept the highest-bonus-only rule and the duck exemption for bowlers until all 42 checks passed. |
| Week 3 pandas report | OpenCode AI assistant | `check_report.py` found two errors; I changed overs notation to `legal_balls / 6` and found dismissals through `player_out` rather than `batter`. |
| Week 4 pytest bodies | OpenCode AI assistant | Ran `check_tests.py` and kept only assertions that went red for the four injected breaks; fixed the test whose "100 credits" wording did not match the real 99.5 XI. |
| Week 4 auto-pick twist | OpenCode AI assistant | The first version checked the team before assigning its captains; I moved captain selection first and added role-minimum filling so `check_rules()` passes. |
| Week 4 README and fresh-clone checks | OpenCode AI assistant | Replaced remembered commands with output captured from the running server, and recorded the missing classmate stranger-test issue as a known gap. |

No AI was used to collect the Cricsheet data or to create commits, pushes or the `v1.0` tag.
