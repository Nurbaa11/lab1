# AI evidence appendix: Assignment #05

| | |
|---|---|
| Student | *Name Surname*, *Student ID* |
| Tool | Claude Code (command-line agent), running in Windows Terminal on the student's laptop |
| Model | Claude Opus 5.5 (`claude-opus-5-5`), Anthropic |
| Date | 22 November 2026 |
| Access given | Read/write access to the laptop file system and shell, granted by the student |
| Instructions file | `AGENTS.md`, loaded automatically through `CLAUDE.md` (`@AGENTS.md`) after commit `b115f9d` |

## 1. Prompts given by the student (verbatim, Kazakh, with translation)

| # | Prompt | Translation |
|---|--------|-------------|
| 1 | «Клауд мен терминалда саған файлдарды жібере аламын ба?» | "Claude, can I send you files in the terminal?" |
| 2 | «@"Downloads\Lesson 10 - Software Engineering - Assignment 05.pdf" осы тапсырманы менің орныма орындап берші, ноутбугыма доступ бердім саған» | "Do this assignment for me; I have given you access to my laptop." |
| 3 | «клауд тапсырманың ішінде bolt.new қолдануды айтылған емес пе?» | "Doesn't the assignment say to use bolt.new?" |
| 4 | «жақсы, бірақ мен одан алдынғы тапсырмаларды bolt.new да жасаған едім. Егер тапсырманың логикасы соған сәйкес болып тұрса онда bolt.new да жасаған дұрыс. Ал егер ... сәйкес келмесе онда өзің дұрыс деген нәрсені жасай бер» | "I did the earlier assignments in bolt.new. If this assignment follows that logic, use bolt.new; otherwise do what you think is right." |

**Disclosure:** the student delegated the full execution of the assignment to
the agent (prompt 2). The agent selected the repository, ran all commands,
wrote the code, tests and documents. The student's own verification steps
are listed in section 4 and must be completed before submission.

## 2. AI work log (what the agent did, in order)

| Step | Agent action | Output used | Problem found / decision |
|------|--------------|-------------|--------------------------|
| 1 | Read the assignment PDF (37 slides) | Task list, deliverables, deadline 23 Nov 2026 | none |
| 2 | Searched the laptop for candidate repositories | Chose LAB10/LAB11 phonebook (`Downloads/git`, repo `Nurbaa11/lab1`) | Rejected the team project EventHub: not the student's own, not small, and the student's standing rule forbids pushing to it. |
| 3 | Answered prompt 3: grep of Assignment 01–03 PDFs | Assignment 03 required Bolt.new for the Smart Campus prototype; Assignment 05 says Smart Campus "is NOT required" and never mentions Bolt.new | Decided Bolt.new does not fit: A05 needs local git, tests, lint and AGENTS.md. |
| 4 | Created new repo, baseline commit, tag `baseline` | `5982f9b` | Original lab repo left untouched. |
| 5 | **Read-only risk review** of baseline before any edit | 15 candidate findings (report, Task 4) | Two candidates later found unsupported (U-01, U-02). |
| 6 | Ran baseline checks (py_compile, ruff, bandit, pytest, import) | `docs/evidence/baseline-checks.txt` | ruff output was very long, so it was re-captured in concise format. |
| 7 | Started Docker Desktop and a throwaway `postgres:17-alpine`, wrote `scripts/repro_baseline.sh` | `docs/evidence/baseline-repro.txt` | **Problem 1:** first run crashed on "show all" because of cp1251 console encoding; kept as finding R-08 and forced UTF-8 for the other scenarios. **Problem 2:** the DELETE injection first showed "3 rows remain" because the crash rolled back the deletion. Payload changed to `x'; DELETE FROM phonebook; SELECT 1 --`, which left 0 rows. **Problem 3:** exit codes were lost in a pipe; script fixed. |
| 8 | Wrote README, AGENTS.md, CLAUDE.md, acceptance criteria, pinned requirements | commit `b115f9d` | Claude Code then auto-loaded AGENTS.md. Its rule "git commit needs human approval" was treated as satisfied by prompt 2; the student must still review every commit (section 4). |
| 9 | Pattern decision and refactor (Repository + test-only Adapter) | commit `77eaae1`, 8 tests | **Problem 4:** tests on PostgreSQL errored because psycopg2 connections do not accept new attributes; fixture rewritten. AC1 test mutation-checked: removing `conn.commit()` makes it fail. Behaviour equality proved by replaying all 16 scenarios. |
| 10 | M1 SQL injection fix | commit `198ae87` | **Problem 5:** ruff "All checks passed" was hollow because default rules skip line length. Added `pyproject.toml` (E,F,W,B, 88 cols) and fixed lines. |
| 11 | M2 search fix | commit `ddefeff` | Final replay showed R-07 data loss still happens on EOF, so R-07 kept open, not claimed fixed. |
| 12 | Final checks, fresh-clone setup check, report | commits `7b66431`, `3beac65`, report commit | Counted crashes from logs: baseline 7, not 6 as first drafted; corrected. Removed a helper package (`pypdf`) the agent had installed into the project venv for reading PDFs. |

## 3. Representative agent prompts and outputs

The student wrote only the four prompts above. The agent's internal steps
were tool calls. Representative commands and their actual results:

```text
$ .venv/Scripts/python -m bandit -q phonebook.py phonebook_v1.py      (baseline)
>> Issue: [B608:hardcoded_sql_expressions] ... phonebook.py:24:33
>> Issue: [B106:hardcoded_password_funcarg] ... phonebook.py:5:7
Total issues (by severity): Low: 2  Medium: 4

### R5 SQL injection in name search: deletes all rows, committed on exit   (baseline)
input the name: (1,)
[exit code: 0]
rows in table after run: 0

$ pytest -q tests/test_mitigation_sql_injection.py      (on tag "refactor", before M1)
4 failed, 1 passed

$ PB_TEST_DSN=<throwaway pg> pytest -q                  (final)
33 passed
```

## 4. Human verification (to be done by the student)

The assignment requires the student to inspect, test and approve every
finding. Steps:

1. Read `git log -p baseline..HEAD` and approve or reject each commit's diff.
2. Run `.venv/Scripts/python -m pytest -q` and `.venv/Scripts/python -m ruff check .` and compare with `docs/evidence/final-checks.txt`.
3. Start the throwaway database (README) and run `bash scripts/repro_baseline.sh baseline` and `bash scripts/repro_baseline.sh HEAD`. Confirm R4/R5/R6 succeed on baseline and fail on HEAD.
4. Open `phonebook.py` at baseline lines 24, 29, 34 and 94 and confirm the f-string SQL by eye.
5. Re-read the risk scores in the report and change any you disagree with.
6. Fill in name and student ID, and adjust the Task 10 reflection if any statement does not match what you checked.

## 5. Verification sources

* Command outputs in `docs/evidence/*.txt` (captured by script, not edited by hand).
* Git history of this repository (`git log --stat baseline..HEAD`).
* bandit rule documentation for B608 and B106 (links printed in the bandit output).
* Course material: Lesson #09 and #10 lectures and practices, listed in the assignment.
