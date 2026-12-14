# Two illegal teams I invented

Both teams below were sent to `POST /teams` while the server was running from
the repository root. These are the exact replies I received.

## 1. Twin Pack — the same player picked twice

Request body:

```json
{
  "team_name": "Twin Pack",
  "owner": "Pranjal",
  "player_ids": ["P122", "P056", "P056", "P075", "P039",
                 "P065", "P012", "P068", "P114", "P101", "P015"],
  "captain": "P122",
  "vice_captain": "P068"
}
```

Status: **400 Bad Request**

```json
{
  "detail": {
    "message": "Twin Pack is not a legal team: Player Fakhar Zaman (P056) is picked twice",
    "problems": ["Player Fakhar Zaman (P056) is picked twice"]
  }
}
```

## 2. Missing Leader — captain not in the XI

Request body:

```json
{
  "team_name": "Missing Leader",
  "owner": "Pranjal",
  "player_ids": ["P122", "P089", "P056", "P075", "P039",
                 "P065", "P012", "P068", "P114", "P101", "P015"],
  "captain": "P001",
  "vice_captain": "P068"
}
```

Status: **400 Bad Request**

```json
{
  "detail": {
    "message": "Missing Leader is not a legal team: Captain MDKJ Perera is not in the team",
    "problems": ["Captain MDKJ Perera is not in the team"]
  }
}
```
