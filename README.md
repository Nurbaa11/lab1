# Phonebook (console, PostgreSQL)

A small console phonebook written for the PP2 course (LAB10/LAB11). It stores
contacts (name, surname, phone) in a PostgreSQL table called `phonebook` and
lets the user add, search, page through and delete them.

This repository is the subject of Software Engineering Assignment #05
(agent readiness and risk governance). The full report is in
[`docs/REPORT.md`](docs/REPORT.md).

## Layout

| Path | Role |
|------|------|
| `phonebook.py` | Entry point: console menu and prompts (LAB11 version) |
| `phonebook_repo.py` | `PhonebookRepository`: every SQL statement, no input/print |
| `tests/` | pytest suite (SQLite adapter by default, PostgreSQL optional) |
| `pyproject.toml` | ruff and pytest settings |
| `phonebook_v1.py` | Older LAB10 version, kept only for reference; not maintained |
| `phonebook.csv` | Sample CSV file for import (currently empty) |
| `scripts/repro_baseline.sh` | Replays menu scenarios against a throwaway database |
| `docs/` | Acceptance criteria, evidence logs and the assignment report |

## Requirements

* Python 3.13 (tested with 3.13.0 on Windows 11)
* PostgreSQL 17 reachable on `localhost:5432`, database `pp2`, user
  `postgres`. The connection settings are still hardcoded in `phonebook.py`
  (`connect()`); see risk R-05 in the report.
* Docker, only if you want a throwaway database for testing

## Setup

```bash
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements-dev.txt   # Windows
# source .venv/bin/activate && pip install -r requirements-dev.txt   # Linux/macOS
```

Throwaway database for local testing:

```bash
docker run -d --name pb-a05-pg -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=pp2 \
  -p 5432:5432 postgres:17-alpine
```

## Run

```bash
.venv/Scripts/python phonebook.py
```

Menu keys: `i` insert (console or CSV), `q` query by column, `d` delete by
phone, `s` show all, `8` prefix search by name, surname or phone, `9` bulk
insert, `p` pagination, `f` exit.
Data typed with `i` is committed when you exit with `f`.

## Checks

```bash
.venv/Scripts/python -m pytest -q                    # no database needed
PB_TEST_DSN="host=localhost port=5432 dbname=pp2_test user=postgres password=<pw>"   .venv/Scripts/python -m pytest -q                  # also against PostgreSQL
.venv/Scripts/python -m ruff check .
.venv/Scripts/python -m bandit -q phonebook.py phonebook_repo.py
bash scripts/repro_baseline.sh HEAD      # needs the Docker database above
```

There is no build step: the program is a single interpreted script.
