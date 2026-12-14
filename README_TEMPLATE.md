# Dugout

<!--
The seven headings a stranger needs. Replace every line of this file,
including this comment. Copy the commands out of the terminal where they
actually worked: do not type them from memory, because that is where the
missing `pip install` comes from.
-->

Three sentences: what Dugout is, whose fantasy league it runs, and what a
person can do with it.

## Setup

```
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Python 3.11 or newer.

## Run it

```
uvicorn dugout.api:app --reload
```

Then open http://127.0.0.1:8000/docs

Say what the person should see when it works.

## The API

Two real calls, with the real responses pasted underneath them.

```
GET /players?role=BOWL
GET /teams/1/points
```

## Tests

```
pytest -q
```

Say how many should pass.

## The twist

What yours does, the rule or method in one paragraph, and the exact request
that shows it working.

## Data

Ball-by-ball match data from [Cricsheet](https://cricsheet.org), used under
their terms. Credit them here; it costs one line and it is not optional.
