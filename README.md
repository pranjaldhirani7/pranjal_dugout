# Dugout

**Advanced Python for AI — LiveX Nano Degree, Batch 3, UMT Lahore**  
Student: **Pranjal Dhirani**

Dugout is a fantasy cricket league engine for the PSL 2026 season. It loads the
142-player pool from a CSV file, builds fantasy teams from player IDs, checks
every team against the league rules, reports the problems it finds, and prints
a league table sorted by cost. Later weeks add a web API, a scoring engine and
a test suite.

## Run it

No third-party packages are needed for Week 1. From the repository root:

```bash
python main.py
```

The program prints the player pool, every team in `data/sample_teams.csv` with
its verdict, the budget left for your own `Dominators` team, and the league
table. Example of the final table:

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

## Repository layout

```
dugout/
    __init__.py     marks the package
    models.py       Player, FantasyTeam and League
    rules.py        league limits and the six rule checks
    loader.py       CSV readers that build players and teams
data/
    players.csv     142 PSL 2026 players
    my_team.csv     your own XI (Dominators)
    sample_teams.csv six class teams plus two test teams
main.py             loads the data and prints the reports
TODO.md             deliverable checklist
```

## League rules

Exactly 11 players, at most 100 credits, at most 7 from one franchise, 1–2
wicket-keepers, 3–5 batters, 1–3 all-rounders, 3–5 bowlers, two different
captains chosen from the XI, and no player picked twice.

## Data source

Player and match data come from [Cricsheet](https://cricsheet.org), used under
the Open Data Commons Attribution License.
