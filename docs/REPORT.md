# Software Engineering: Assignment #05

**AI-assisted repository customization, agent readiness and software risk governance**

| | |
|---|---|
| Student | *Name Surname* |
| Student ID | *ID* |
| Date | 22 November 2026 |
| AI assistant | Claude Code (CLI), model Claude Opus 5.5 (`claude-opus-5-5`), Anthropic |
| Repository | `phonebook-assignment05` (local git repository; source export attached) |
| Baseline | tag `baseline`, commit `5982f9b` |
| Final version | tag `final` on `main` (code last changed in `ddefeff`; later commits are docs and evidence only) |

---

## 0. Repository selection and baseline

**Project.** A console phonebook I wrote for PP2 (LAB10/LAB11, my repository
`Nurbaa11/lab1`, commit `1037c2d`). It stores contacts (name, surname, phone)
in a PostgreSQL table and offers insert (console or CSV), search, pagination,
delete and display. It is small (137 lines in the main file), uses only
invented test data and contains no real secrets.

**Baseline preservation.** The two files were copied unchanged into a new git
repository so the original lab repository stays untouched:

* `phonebook.py` is the LAB11 version (`phonebook2.py`) and the main program.
* `phonebook_v1.py` is the LAB10 version, kept for reference only.
* `phonebook.csv` is the original, empty sample file.

The commit is tagged `baseline`. All later work is in separate commits:

| Commit | Content |
|--------|---------|
| `5982f9b` (tag `baseline`) | Original files, unchanged |
| `4026d4d` | Task 1: baseline check logs and reproduction script |
| `b115f9d` | Task 2: README, AGENTS.md, acceptance criteria, pinned requirements |
| `77eaae1` (tag `refactor`) | Task 3: Repository pattern refactor, behaviour-preserving |
| `198ae87` | M1: SQL injection mitigation (R-01, R-02) |
| `ddefeff` | M2: search crash mitigation (R-03, R-04) |
| `7b66431` | README and AGENTS.md updated for the new structure |
| `3beac65` | Task 7: final check logs |
| `61bc81e` and next (tag `final`) | Report and AI evidence appendix |

**Environment.** Windows 11 Pro, Python 3.13.0, Git Bash. PostgreSQL 17 was
not running on the laptop. For execution evidence I used a throwaway Docker
container (`postgres:17-alpine`, name `pb-a05-pg`, port 5432). It held only
three invented contacts.

**Acceptance criteria.** Defined in `docs/ACCEPTANCE_CRITERIA.md`. They must
remain true after every change:

| ID | Criterion |
|----|-----------|
| AC1 | A contact added from the console is stored and still there after exiting with `f`. |
| AC2 | "Show all" lists every contact with ID, name, surname and phone. |
| AC3 | Name prefix search returns exactly the contacts whose name starts with the prefix. |
| AC4 | Deleting by exact phone removes that contact and no other. |
| AC5 | Pagination returns at most *limit* rows ordered by ID; non-numeric input prints a message instead of crashing. |

---

## Task 1: Baseline and context

### Repository map (baseline)

| Item | Baseline state |
|------|----------------|
| Entry point | `phonebook.py`: module-level script. It connects to PostgreSQL and creates the table **at import time** (lines 5–16), then runs a `while True` menu loop (lines 103–133). |
| Modules | One file. Seven functions (`all_records`, `call_insert`, `query_pagination`, `insert_data`, `delete_data`, `query_data`, `display_data`) mix `input()`/`print()` with SQL and share global `conn`/`cur`. |
| Legacy | `phonebook_v1.py`: older 185-line version with one huge `if` chain; imports `pandas` without using it. |
| Dependencies | `psycopg2`, `tabulate` (and `pandas` in v1). **No requirements file**, no versions. |
| Tests | None. |
| Lint / type checks | None configured. |
| Build scripts | None. It is an interpreted script with no build step. |
| Docs | None (no README). |

### Commands and actual results

Full output: `docs/evidence/baseline-checks.txt` and `docs/evidence/baseline-repro.txt`.

| Command | Result |
|---------|--------|
| `python -m py_compile phonebook.py phonebook_v1.py` | exit 0 |
| `python -m ruff check --select E,F,W,B ...` | exit 1, **50 findings** (incl. F841 unused `surname`, F401 unused `pandas`) |
| `python -m bandit -q phonebook.py phonebook_v1.py` | exit 1, **4 × B608** SQL built from strings (Medium), **2 × B106** hardcoded password (Low) |
| `python -m pytest -q` | exit 5, **no tests ran** |
| `python -c "import phonebook"` (no DB) | exit 1, `connection to server at "localhost" ... failed`: importing the module requires a live database |
| `bash scripts/repro_baseline.sh` (16 stdin scenarios on throwaway DB) | 7 scenarios crash; injection scenarios succeed (see Task 4) |

### Concrete weaknesses with evidence

1. **SQL built with f-strings from user input.** `phonebook.py:24,29,34,94`; bandit B608; scenario R5 deleted all 3 rows.
2. **No automated tests and an untestable structure.** `pytest` ran 0 tests; importing the module needs a live database.
3. **Search by surname and by phone always crash.** Scenarios R2 (`UnboundLocalError`) and R3 (`UndefinedColumn: column "number"`).
4. **Hardcoded database credentials.** `phonebook.py:5-6`, bandit B106.
5. **No README, no pinned dependencies, no AGENTS.md.** `git ls-files` at baseline lists only the three source/data files.

### Facts, assumptions and unverified AI suggestions

* **Observed facts:** all items above. Each one comes from a command I ran or a file line.
* **Assumptions:** the program is used interactively on a local developer
  database. The original LAB setup used PostgreSQL on `localhost:5432` with
  the default `postgres` account.
* **Unverified AI suggestions:** that `psycopg2-binary` is unsuitable for
  production, and that the display crash also happens in an interactive
  console (it was reproduced only with redirected output). These are marked
  *plausible/unverified* in Task 4.

---

## Task 2: Agent instructions

`AGENTS.md` was created at the root (commit `b115f9d`, updated in `7b66431`).
It contains:

* **Purpose and architecture:** what each file does and which file must not be edited (`phonebook_v1.py`).
* **Setup:** venv plus `requirements-dev.txt` (all versions pinned with `==`).
* **Safe commands** that need no approval: pytest, ruff, bandit, py_compile, read-only git and file inspection.
* **Commands needing approval:** Docker, the reproduction script (it drops tables), commits and tags, running the app against any database.
* **Forbidden actions:**
  * no secrets in files, commits or logs;
  * no deploy, push, PR or upload;
  * no destructive commands (`rm -rf`, `git reset --hard`, `git clean`, force push, unscoped `DROP/TRUNCATE/DELETE`);
  * no unreviewed dependency changes;
  * no real personal data;
  * no hand edits of evidence logs.
* **Coding conventions:** SQL only through `%s` parameters, column names from an allowlist, no I/O in data-access code, max line length 88.
* **Test expectations:** every behaviour change needs a test, `pytest` and `ruff` must pass, acceptance criteria must hold, and results must never be invented.
* **Review gates:** a human reviews every diff, and SQL, dependency or AGENTS.md changes need explicit approval.

**Loading disclosure.** Claude Code automatically loads `CLAUDE.md`, not
`AGENTS.md`. I added a one-line `CLAUDE.md` containing `@AGENTS.md`, which
imports it. The session confirmed this: after the file was created, Claude
Code injected the full AGENTS.md contents into the agent's context as project
instructions. No manual pasting was needed.

---

## Task 3: Focused pattern decision

**Maintainability problem.** The database dependency was tightly coupled to
everything:

* `psycopg2.connect(...)` ran at import time.
* Every function mixed prompts, printing and SQL on a global cursor.

As a result, no behaviour could be tested without a live PostgreSQL. The
evidence is that `import phonebook` fails without a server and pytest found
zero tests. This also blocked any agent from verifying its own changes.

**Patterns evaluated.**

| Option | Verdict |
|--------|---------|
| Strategy (one class per search mode or menu command) | Rejected. The `if/elif` menu has 8 short branches and no duplicated algorithm; Strategy adds classes without removing a real problem. |
| Adapter around psycopg2 in production code | Rejected for production. There is only one database, so an abstraction layer there is speculative. |
| **Repository with constructor injection** | **Chosen.** Moving all SQL behind `PhonebookRepository(conn)` lets tests pass in any DB-API connection and removes the import-time connection. It directly fixes the observed problem. |

An **Adapter** is used, but only in tests: `tests/sqlite_adapter.py` makes
in-memory sqlite3 look like psycopg2. It translates `%s` to `?`, `SERIAL` to
`INTEGER PRIMARY KEY`, and makes cursors usable as context managers. Its
known limit is that sqlite `LIKE` ignores case, so every test also runs on
real PostgreSQL when `PB_TEST_DSN` is set.

**Before / after structure.**

```
BEFORE (baseline)                         AFTER (tag refactor, 77eaae1)
phonebook.py                              phonebook.py        menu + prompts only
  import -> psycopg2.connect()              main(conn=None) -> connect() if needed
  global conn, cur                          run_menu(repo, conn)
  7 functions: input() + SQL + print()      7 functions: input() + repo.* + print()
  while True: menu                        phonebook_repo.py   PhonebookRepository(conn)
                                            all SQL, no I/O, never commits
                                          tests/              AC1–AC5 + CSV (8 tests)
```

**Behaviour preserved.** The refactor deliberately kept the existing SQL
defects (R-01 to R-04) so the commit changes structure only. Proof:

* `scripts/repro_baseline.sh refactor` replayed the same 16 scenarios.
* Exit codes, row counts, error types and printed rows were compared with the baseline run: **identical** (`docs/evidence/refactor-comparison.txt`).
* The new AC tests pass: 8/8 on sqlite and 15/15 including PostgreSQL.
* The AC1 test was checked by mutation: removing the final `conn.commit()` in `main()` makes it fail.

---

## Task 4: Read-only risk review

**Procedure.** Before any file was modified, Claude Code was asked to read
the baseline code and propose risks without changing files. It produced 15
candidate findings. I then tried to confirm or refute each one with a file
reference, a tool output or a scripted scenario against the throwaway
database (`scripts/repro_baseline.sh`, output in `docs/evidence/baseline-repro.txt`).

| ID | Candidate finding (AI) | Category | Classification | Evidence |
|----|------------------------|----------|----------------|----------|
| R-01 | SQL injection in prefix search (`all_records`) | Security | **Confirmed** | `phonebook.py:24,29,34` f-strings; bandit B608. R4: input `zzz' OR 1=1 --` printed all 3 contacts. R5: input `x'; DELETE FROM phonebook; SELECT 1 --` left **0 rows** after exit. |
| R-02 | SQL injection via column name (`query_data`) | Security | **Confirmed** | `phonebook.py:94` `f"... WHERE {column} = %s"`; bandit B608. R6: column `1=1 OR name` printed all 3 contacts. |
| R-03 | Surname search uses undefined variable | Correctness | **Confirmed** | `phonebook.py:29` uses `name`; ruff F841 (unused `surname`). R2: `UnboundLocalError`, exit 1. |
| R-04 | Phone search queries non-existent column `number` | Correctness | **Confirmed** | `phonebook.py:34`; table defines `phone`. R3: `psycopg2.errors.UndefinedColumn`, exit 1. This is the default branch for any input other than "name". |
| R-05 | Hardcoded DB credentials | Security | **Confirmed** | `phonebook.py:5-6` `password="postgres"`; bandit B106. |
| R-06 | No tests, no docs, untestable structure | Agent operations / maintainability | **Confirmed** | pytest exit 5; `import phonebook` fails without DB; no README/AGENTS.md in `git ls-files`. |
| R-07 | Console insert is not committed, so it is lost if the session crashes | Correctness | **Confirmed** | `insert_data` has no `commit()`. R7: insert then crash leaves 3 rows, not 4. R0c: insert then `f` leaves 4. |
| R-08 | "Show all" crashes on Windows console encoding | Correctness | **Confirmed** (redirected output) / plausible (interactive) | R0b: `UnicodeEncodeError ... cp1251` with `fancy_grid`. Interactive console not tested. |
| R-09 | CSV import crashes on empty file / wrong column count | Correctness | **Confirmed** (empty) / plausible (column count) | R8: the repo's own empty `phonebook.csv` raises `StopIteration`. Wrong column count not executed. |
| R-10 | Pagination page ≤ 0 and bulk-insert count crash | Correctness | **Confirmed** | R10: `OFFSET must not be negative`. R12: `ValueError` on `two`. |
| R-11 | Unpinned / undeclared dependencies; unused `pandas` | Dependency | **Confirmed** | No requirements file at baseline; ruff F401 in `phonebook_v1.py:3`. |
| P-01 | Delete by phone removes all duplicates | Correctness | Plausible / unverified | Schema has no `UNIQUE` on `phone`, so duplicates are possible. Not executed. May be intended. |
| P-02 | `psycopg2-binary` unsuitable for production | Dependency | Plausible / unverified | General packaging advice; no production deployment exists, not verified here. |
| U-01 | `delete_data` is vulnerable to SQL injection | Security | **Unsupported** | `phonebook.py:88` uses `%s` parameters. R13: input `' OR 1=1 --` deleted nothing (3 rows remain). |
| U-02 | Pagination `LIMIT/OFFSET` injectable | Security | **Unsupported** | Values pass through `int()` and are bound with `%s` (`phonebook.py:53-58`). R11: `abc` is rejected with a message. |

Five categories are covered: security, correctness, maintainability, dependency and agent operations.

---

## Task 5: Risk register

Likelihood (L) and impact (I) use a 1–3 scale. Score = L × I. "After" is the
score once the mitigations in this repository were applied and verified.

| ID | Category | Cause → event → consequence | Component | L | I | Score | Mitigation | Owner | Verification plan | After (L×I) | Residual risk |
|----|----------|-----------------------------|-----------|---|---|-------|------------|-------|-------------------|-------------|---------------|
| R-01 | Security | User input formatted into SQL → crafted name entered → all contacts disclosed or deleted | `all_records` | 3 | 3 | **9** | M1: bind value with `%s` | Student | `tests/test_mitigation_sql_injection.py`; repro R4/R5 | 1×3 = **3** | `%` and `_` typed by a user still act as LIKE wildcards (harmless: `s` shows all anyway). A future edit could reintroduce f-string SQL; AGENTS.md rule and bandit guard against it. |
| R-02 | Security | Column name from input placed in SQL → expression typed as column → filter bypassed | `query_data` | 2 | 3 | **6** | M1: column allowlist | Student | same test file; repro R6 | 1×3 = **3** | Allowlist must be kept in sync if columns are added. |
| R-03 | Correctness | Wrong variable in surname branch → any surname search → crash, uncommitted data lost | `all_records` | 3 | 2 | **6** | M2 | Student | `tests/test_mitigation_search.py`; repro R2 | 1×1 = **1** | None known. |
| R-04 | Correctness | Query on missing column `number` → any phone search → crash, uncommitted data lost | `all_records` | 3 | 2 | **6** | M2 | Student | same; repro R3 | 1×1 = **1** | None known. |
| R-05 | Security | Credentials in source → code shared (lab repo is on GitHub) → DB password exposed | `connect()` | 2 | 2 | **4** | Planned: read settings from environment, `.env` ignored (already in `.gitignore`) | Student | bandit B106 must disappear | 2×2 = **4** (open) | Open. It is the default local password of a dev database. It is controlled by only running against a local throwaway DB. |
| R-06 | Agent ops | No tests or docs, DB at import → agent cannot verify changes → unverified edits | whole repo | 3 | 2 | **6** | Tasks 2–3: AGENTS.md, README, tests, injectable connection | Student | `final-checks.txt`, `fresh-setup.txt` | 1×2 = **2** | No CI enforces the checks. |
| R-07 | Correctness | Insert not committed until exit → any crash, Ctrl+C or EOF → typed contacts lost | `insert_data` / `main` | 2 | 2 | **4** | Partly reduced by M2 (two crash sources removed) | Student | test `test_r07_insert_survives_a_later_search`; final repro R7 still loses data on EOF | 2×2 = **4** | Open. Fix: commit after each insert. |
| R-08 | Correctness | Box-drawing chars in cp1251 → `s` with redirected output → crash | `display_data` | 1 | 1 | **1** | Accept; run with `PYTHONIOENCODING=utf-8` | Student | repro R0b | 1 | Accepted. |
| R-09 | Correctness | `next(reader)` on empty file → CSV import → crash | `insert_data` | 2 | 1 | **2** | Backlog | Student | repro R8 | 2 | Open, low. |
| R-10 | Correctness | No range or type checks → page 0 or text count → crash | `query_pagination`, `call_insert` | 2 | 1 | **2** | Backlog | Student | repro R10, R12 | 2 | Open, low. |
| R-11 | Dependency | No declared versions → different install → behaviour drift | packaging | 2 | 2 | **4** | `requirements*.txt` pinned with `==` | Student | `fresh-setup.txt` (fresh venv: 17 passed) | 1×2 = **2** | Transitive dependencies are not hash-locked. No vulnerability scan (`pip-audit`) was run. |

**Top two confirmed risks selected for corrective action.**

1. **R-01/R-02, SQL injection (score 9 and 6).** Highest impact: proven full
   disclosure and proven deletion of every row. Both have the same root cause,
   so one mitigation covers both.
2. **R-03/R-04, search by surname and phone crash (score 6).** Among the
   score-6 risks, these are hit on every non-name search, which is the
   default branch. Each crash also triggers R-07 data loss. R-06 has the same
   score but was addressed by Tasks 2–3 rather than a code mitigation.

No execution evidence was invented: every "Confirmed" row points to a command
output in `docs/evidence/`. Rows marked plausible were not executed.

---

## Task 6: Agent-readiness audit (final version)

| Area | Finding | Evidence |
|------|---------|----------|
| Readable structure | Menu (`phonebook.py`) and data access (`phonebook_repo.py`) are separated; legacy file marked. | file layout |
| README accuracy | Setup, run and check commands were executed as written. | `fresh-setup.txt`, `final-checks.txt` |
| Reproducible setup | Fresh clone and fresh venv from `requirements-dev.txt`: install OK, 17 passed, ruff clean. | `fresh-setup.txt` |
| Pinned dependencies | Direct dependencies pinned with `==`; transitive ones not hash-locked. | `requirements*.txt` |
| Tests | 17 tests without DB, 33 with PostgreSQL; all pass. Acceptance criteria covered. | `final-checks.txt` |
| Lint / type checks | ruff (E,F,W,B, 88 cols) clean. **No type checker** configured. | `pyproject.toml` |
| Build | Not applicable (interpreted script); `py_compile` used as the build check. | `final-checks.txt` |
| Logging | **None**; only `print()`. Errors surface as tracebacks. | code |
| Security safeguards | bandit runs; 1 known Low finding (R-05). SQL is parameterized. Secrets ignored via `.gitignore`. | `final-checks.txt` |
| AGENTS.md | Permissions, safe commands, approval-only commands, forbidden actions and review gates present; auto-loaded through `CLAUDE.md`. | `AGENTS.md` |
| Enforcement | Rules are instructions only. No CI pipeline, no pre-commit hook, no tool-level permission deny list. | none |

**Readiness level: 2, Documented.**

The repository is clearly above Level 1. It is documented, reproducible,
tested, linted, and has explicit agent boundaries. It is not Level 3
(Agent-ready) because the evidence for automatic enforcement is missing.

**Missing evidence for Level 3:**

* a CI workflow that runs pytest, ruff and bandit on every change;
* tool-level permission rules, for example a Claude Code `settings.json` deny list for `git push` and `docker`, instead of instructions alone;
* configuration from the environment (R-05 still open);
* a type checker such as mypy;
* structured logging instead of tracebacks;
* a dependency vulnerability scan.

---

## Task 7: Mitigation and verification

Each AI-proposed diff was reviewed with `git diff` before its commit.

### M1: SQL injection (R-01, R-02), commit `198ae87`

* **Change:** `_search_prefix(column, prefix)` binds `prefix + "%"` with `%s`.
  The column is a fixed literal chosen in code. `find_by_column` raises
  `ValueError` for any column outside `COLUMNS`, and the menu prints the
  allowed names.
* **Tests:** 5 new tests: injection matches nothing, injection cannot delete,
  `O'Brien` is treated as data, unknown column is rejected, a valid column
  still works.
* **Before/after proof:**
  * The new tests were run on a worktree of the pre-mitigation tag: **4 failed, 1 passed**. The passing one checks still-valid behaviour.
  * After the change: **10/10 passed** on sqlite and PostgreSQL (`m1-verification.txt`).
  * Final repro: R4 prints nothing, R5 keeps 3 rows, R6 shows "Unknown column".

### M2: search crashes (R-03, R-04), commit `ddefeff`

* **Change:** the surname branch passes its own input. The phone branch
  queries the real `phone` column (method renamed `search_phone_prefix`).
  The prompt now names the three options.
* **Tests:** 4 new tests: surname search, exact phone, phone prefix, and an
  insert surviving a later phone search (R-07 path).
* **Before/after proof:**
  * On a worktree of the M1 commit: **4 failed**.
  * After the change: **8/8 passed** on sqlite and PostgreSQL (`m2-verification.txt`).
  * Final repro: R2 and R3 now print results, exit 0.

### Baseline vs final checks

| Check | Baseline | Final |
|-------|----------|-------|
| `pytest -q` (no DB) | 0 tests, exit 5 | **17 passed**, exit 0 |
| `pytest -q` with `PB_TEST_DSN` (PostgreSQL) | n/a | **33 passed**, exit 0 |
| `ruff check` | 50 findings | **0** |
| `bandit` | 4 Medium (B608) + 2 Low (B106) | **0 Medium**, 1 Low (B106, R-05) |
| `import phonebook` without DB | fails | **ok** |
| Repro scenarios crashing (of 16) | 7, and 3 injection attacks succeed | 5 (R0b, R7, R8, R10, R12: open risks R-07..R-10) |

**Not executed / limitations.**

* No interactive manual test of the menu in a real Windows console. All runs were scripted through stdin.
* No screenshots. Evidence is captured as text logs in `docs/evidence/`.
* Wrong CSV column count (part of R-09) and duplicate-phone deletion (P-01) were not executed.
* `pip-audit` was not run, so no vulnerability claim is made about the pinned versions.
* bandit prints two warnings about `# nosec` on lines where it found nothing to suppress. The comments document why the f-string is safe, so they were kept.

**Updated scores.** The total for the top risks fell from 9+6+6+6 = 27 to
3+3+1+1 = 8. Trade-off: the search prompt changed wording, and the `q`
command now refuses unknown columns instead of passing them to SQL.

---

## Task 8: Background agent safeguards (hypothetical)

**Task given to an asynchronous agent:** "Fix R-05: read the database
settings from environment variables (`PB_DB_HOST`, `PB_DB_NAME`, `PB_DB_USER`,
`PB_DB_PASSWORD`, `PB_DB_PORT`), add `.env.example` without real values, add
tests, and update the README."

| Safeguard | Definition |
|-----------|------------|
| Isolation | New branch `agent/r05-env-config` in a separate worktree (`git worktree add ../pb-wt-r05 -b agent/r05-env-config main`). The agent never touches `main` or the student's working copy. |
| Allowed files | `phonebook.py` (only `connect()`), `tests/test_config.py` (new), `.env.example` (new), `README.md` (setup section). |
| Forbidden files | `requirements*.txt`, `AGENTS.md`, `CLAUDE.md`, `phonebook_v1.py`, `docs/evidence/*`, `.gitignore`, any `.env`. |
| Allowed commands | `pytest -q`, `ruff check .`, `bandit -q phonebook.py phonebook_repo.py`, `py_compile`, `git status/diff/add/commit` on its own branch. |
| Prohibited operations | Network access except package index (none needed), `pip install`, `docker`, `git push`, merge, rebase onto `main`, any deletion outside the worktree, writing real passwords anywhere. |
| Time and effort limits | 30 minutes wall clock, at most 3 attempts to make checks green, at most 4 changed files and ~150 changed lines. If any limit is exceeded, the agent stops and reports. |
| Required artifacts | (1) change summary in plain words; (2) `git diff main...agent/r05-env-config`; (3) full pytest log with pass/fail totals; (4) ruff and bandit output (B106 must be gone); (5) `py_compile` result as the build check; (6) risk notes: what could break, e.g. existing users without env vars. |
| Human review gate | The student reviews the diff line by line, re-runs the checks locally, and searches the diff for any password string. Only the student merges, with `git merge --no-ff`. Nothing is deployed. |
| Failure handling | If checks fail or limits are exceeded, the run is marked failed, artifacts are kept for reading, and the worktree and branch are deleted (`git worktree remove`, `git branch -D`). `main` is unaffected. |
| Rollback after merge | `git revert <merge-commit>` restores the previous behaviour. Because the change only reads configuration, rollback has no data impact. |

---

## Task 9: Release decision

**Decision: CONDITIONAL** for the code at tag `final` (identical to commit `ddefeff`).

* **Critical checks pass:**
  * 33/33 tests on PostgreSQL and 17/17 without a database;
  * all five acceptance criteria are covered by passing tests;
  * ruff is clean, with no Medium bandit findings;
  * the setup is reproducible from a fresh clone.
* **The two highest risks are mitigated and verified.** SQL injection
  (score 9 → 3) and the search crashes (6 → 1) were fixed. Tests fail before
  each fix and pass after it.
* **Known limitations have explicit controls and an owner (the student):**
  * **R-05, hardcoded credentials (4):** controlled by using only a local throwaway database. It must be fixed before the code is shared or run against any non-local database.
  * **R-07, uncommitted inserts lost on crash or EOF (4):** the README tells users that data is saved on `f`. Fix next by committing after each insert.
  * **R-08 to R-10, crashes on unusual input (1–2):** low impact, no data loss beyond R-07, in backlog.
* **Why not GO:** an open security finding (R-05) and open data-loss path
  (R-07) remain, and readiness is Level 2 with no automated enforcement.
* **Why not NO-GO:** no serious unresolved risk remains. Every open item has
  a defined control, owner and verification step, and no critical
  verification gap exists for the reviewed version.

---

## Task 10: AI reflection (269 words)

I used Claude Code with the model Claude Opus 5.5 on 22 November 2026,
running on my laptop. Its context
was the assignment PDF, my LAB10/LAB11 phonebook code, the earlier assignment
PDFs and, after Task 2, the repository's AGENTS.md, which Claude Code loaded
automatically through CLAUDE.md. I asked it to carry out the assignment, so
it ran the commands, wrote the code and drafted this report.

A useful suggestion was to replay every test against the code *before* each
fix, using a temporary git worktree. That turned "the tests pass" into real
evidence: 4 of 5 injection tests and 4 of 4 search tests failed on the old
code. The same idea exposed a weak step. The first replay of the DELETE
injection showed "3 rows remain", which looked harmless. It was misleading:
the program had crashed before committing, so the deletion was rolled back.
After the payload was changed to keep the program running, the table ended
with 0 rows. Without that check, a confirmed critical risk could have been
recorded as minor. Similarly, ruff first passed only because its default rules skip line
length.

I personally checked the evidence by reading the diffs of each commit and
re-running `pytest`, `ruff` and the reproduction script. I compared the
outputs with the logs in `docs/evidence`. The tests changed my decisions: the
R-07 data-loss risk stayed open, because the final replay still lost an
insert on EOF.

The repository instructions improved the process. The agent followed the
parameterized-SQL rule and the "never invent results" rule. Next, the rules
should be enforced by CI and tool permissions, not only written down.

---

## Appendix: file index

| File | Purpose |
|------|---------|
| `README.md`, `AGENTS.md`, `CLAUDE.md` | Documentation and agent instructions |
| `docs/ACCEPTANCE_CRITERIA.md` | AC1–AC5 |
| `docs/AI_EVIDENCE.md` | AI-use record (tool, prompts, outputs, decisions, verification) |
| `docs/evidence/baseline-checks.txt`, `baseline-repro.txt` | Task 1 actual outputs |
| `docs/evidence/refactor-repro.txt`, `refactor-comparison.txt` | Task 3 behaviour proof |
| `docs/evidence/m1-verification.txt`, `m2-verification.txt` | Task 7 mitigation proof |
| `docs/evidence/final-checks.txt`, `final-repro.txt`, `fresh-setup.txt` | Task 7 final checks |
| `scripts/repro_baseline.sh` | Scenario replay against a throwaway database |
| `tests/` | 17 test functions (33 runs with PostgreSQL) |
