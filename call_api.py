"""Call the Dugout API the way another program would.

Leave the server running in its own terminal, then run this file in a second
one: python call_api.py
"""

import json

import requests

BASE = "http://127.0.0.1:8000"

print(requests.get(f"{BASE}/health").json())

bowlers = requests.get(f"{BASE}/players", params={"role": "BOWL"}).json()
print(f"{bowlers['count']} bowlers in the pool")

with open("data/good_teams.json", encoding="utf-8") as f:
    team = json.load(f)[0]
response = requests.post(f"{BASE}/teams", json=team)
print(response.status_code, response.json())
