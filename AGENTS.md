# AGENTS.md: instructions for coding agents

Read this file before changing anything in this repository. It applies to any
AI coding agent (Claude Code, Codex, Copilot agent, etc.) and to humans.

## Purpose

Console phonebook for a university lab. Contacts (name, surname, phone) live
in a PostgreSQL table `phonebook`. The repository is a course exercise: it
holds no production system and no real personal data.

## Architecture

* `phonebook.py`: console menu (input/print). `main(conn=None)` opens the
  connection, so tests can inject one. Importing it must not connect.
* `phonebook_repo.py`: `PhonebookRepository`, the only place with SQL. It
  never commits; the menu decides when a transaction ends.
* `phonebook_v1.py`: legacy LAB10 version. Do not edit; do not "fix" it.
* `tests/`: pytest suite. Tests must run without a real PostgreSQL server
  (`tests/sqlite_adapter.py`). Set `PB_TEST_DSN` to also run them against a
  throwaway PostgreSQL database; never point it at a real one, the fixture
  drops the `phonebook` table.
* `scripts/repro_baseline.sh`: manual scenarios against a throwaway Docker
  database on `localhost:5432`.
* `docs/`: acceptance criteria, evidence logs, report.

## Setup

```bash
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements-dev.txt
```

## Safe commands (allowed without asking)

* `.venv/Scripts/python -m pytest -q`
* `.venv/Scripts/python -m ruff check .`
* `.venv/Scripts/python -m bandit -q phonebook.py phonebook_repo.py`
* `.venv/Scripts/python -m py_compile <file>`
* `git status`, `git diff`, `git log`, `git show`
* Read-only file inspection (`cat`, `grep`, `ls`).

## Commands that need human approval first

* `bash scripts/repro_baseline.sh` and any `docker run|rm|stop`: they start
  and drop tables in a database. Only ever against the throwaway container
  `pb-a05-pg`.
* `git commit`, `git tag`, creating branches.
* Running `phonebook.py` interactively against any database.

## Forbidden actions

* Never write secrets, passwords or tokens into files, commits or logs. Do not
  add new credentials; database settings must come from the environment.
* Never deploy, publish, `git push`, open pull requests or upload anything.
* Never run destructive commands: `rm -rf`, `git reset --hard`, `git clean`,
  `git push --force`, `DROP`/`TRUNCATE`/`DELETE` without `WHERE` on any
  database other than the throwaway container.
* Never add, remove or upgrade a dependency without a human reviewing the
  change to `requirements*.txt`. Versions stay pinned with `==`.
* Never use real personal data in tests or fixtures. Use invented names and
  `+7701000000x` style phone numbers.
* Never edit `docs/evidence/*` by hand: these are captured command outputs.

## Coding conventions

* Python 3.13, standard library first, 4-space indentation, max line 88.
* All SQL must use driver parameters (`%s`). Never build SQL with f-strings,
  `%` or `+` from user input. Column names must come from a fixed allowlist.
* Keep `input()`/`print()` out of data-access code so it can be tested.
* Small, focused commits; one concern per commit.

## Test expectations

* Every behaviour change comes with a pytest test.
* `pytest -q` must pass and `ruff check` must report no errors in files you
  touched before you hand work back.
* Acceptance criteria in `docs/ACCEPTANCE_CRITERIA.md` must keep passing.
* Report the exact commands you ran and their real output. If you could not
  run something, say so; never invent results.

## Review gates

A human reviews every diff before it is committed. Changes to SQL, to
dependency files, or to this file need explicit approval.
