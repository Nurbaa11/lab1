# Software Engineering: Assignment #06

**AI-enabled software engineering, agentic code review, security, and code-based versus low-code evaluation**

| | |
|---|---|
| Student | **Nurbek Khojabergen** |
| Student ID | **24B032100** |
| Group | **Thursday 14:00–17:00** |
| Assignment | **#06** |
| Chosen application | **Student event organizer: "Python Workshop" registration check** |
| Date | 30 November 2026 |
| AI assistant | Claude Code (CLI), model Claude Opus 5.5 (`claude-opus-5-5`), Anthropic |
| Source code | https://github.com/Nurbaa11/lab1/tree/assignment06 (on GitHub the tags are `a06-baseline`, `a06-code-v1`, `a06-lowcode-v1`, `a06-final`) |
| Environment | Windows 11 Pro, Python 3.13.0, Microsoft Excel 16.0 (desktop, already installed), Git Bash |

---

## Task 1: Baseline and requirements

### User, problem, feature and scope (218 words)

**User.** A student club organiser who runs small free events, such as a
weekend Python workshop, and the students who sign up for them.

**Problem.** Sign-ups currently arrive through a chat. The organiser checks
each message by hand. People register twice, ask for more seats than are
left, or send unusable contact details. The organiser often finds out only
on the day that the room is overbooked.

**Feature.** One operation: *register a request for an event*. A request has
a name, an email address and a number of seats. The feature validates the
request against fixed rules, checks it against the registrations already
accepted, and returns one decision: ACCEPTED or REJECTED. It also returns
one clear message and the number of seats left. An accepted request is added
to the registration list, so the next request sees the updated state.

**Scope.** In scope: the validation rules, the duplicate and capacity
checks, the decision, the message, and the updated seat count. Out of
scope: payments, login, email sending, cancellations, editing
registrations, several events at once and any real personal data. Only
invented sample data is used. The same feature is built twice: once in
Python code and once in Microsoft Excel formulas (low-code). Both use
identical inputs, rules, outputs and sample data so the two can be
compared with one shared test suite.

### Feature contract

| Input | Type | Example |
|-------|------|---------|
| name | text | `Dana Serikova` |
| email | text | `dana@example.com` |
| seats | number, or text typed by the user | `2` |
| state | accepted registrations (name, email, seats) | sample data below |
| settings | capacity 10, max 4 seats per request | |

Rules are checked in order. The first failing rule decides the message.

| # | Rule | Message when it fails |
|---|------|-----------------------|
| R1 | Name, trimmed, has 2–50 characters | `Name must be 2-50 characters` |
| R2 | Email, trimmed and lower-cased: exactly one `@`, text before it, a `.` inside the domain that is not its first or last character, no spaces | `Invalid email address` |
| R3 | Seats is a whole number 1–4 (`abc`, empty, `2.5` fail; `"3"` typed as text counts as 3) | `Seats must be a whole number from 1 to 4` |
| R4 | Email not already registered (case-insensitive) | `This email is already registered` |
| R5 | Seats requested ≤ seats left | `Not enough seats: N left` |

| Output | Values |
|--------|--------|
| status | `ACCEPTED` or `REJECTED` |
| message | `Registered`, or the first failing rule's message |
| seats left | seats left after the request; unchanged when rejected |

**Sample data, the initial state of every test:** Aigerim Sadykova,
aigerim@example.com, 3 seats; Bolat Nurlanov, bolat@example.com, 2 seats.
Capacity 10, so 5 seats are left. All names and emails are invented and
use the reserved `example.com` domain.

### Acceptance criteria

| ID | Criterion (observable) |
|----|------------------------|
| AC1 | A valid request within capacity returns ACCEPTED, `Registered`, and seats left reduced by the seats requested. |
| AC2 | Invalid name, email or seats (empty, whitespace-only, 0, 5, decimal, non-numeric) returns REJECTED with the rule's message, and the state does not change. |
| AC3 | A repeated email, in any letter case or with surrounding spaces, returns REJECTED `This email is already registered`. |
| AC4 | Too many seats returns REJECTED `Not enough seats: N left` with the correct N. Exactly the seats left is ACCEPTED and leaves 0. |
| AC5 | After a rejection the next valid request is processed normally (no crash, no broken state). |
| AC6 | Every decision shows exactly one message from the table; no raw error, traceback or spreadsheet error value reaches the user. |

### Starting version, tools and environment

* **Starting version:** git tag `baseline` (`85660b2`). It contains only the
  contract and the shared test suite `tests/cases.json`, committed before
  either implementation existed.
* **Tools:**
  * Python 3.13.0 with pytest 9.0.3, ruff 0.8.4, bandit 1.8.0 and pip-audit 2.7.3;
  * pywin32 308, used only to drive Excel;
  * Microsoft Excel 16.0;
  * git;
  * Claude Code.

---

## Task 2: Code-based implementation (Python)

### Architecture: validation, core logic and output are separate

```
eventreg/validation.py   clean_name / clean_email / clean_seats   raw input -> clean value or ValueError(rule message)
eventreg/core.py         Event(capacity, max_seats, registrations); register(event, name, email, seats) -> Decision
eventreg/storage.py      load/save registrations.csv (escapes formula-like cells, reports damaged files)
eventreg/cli.py          command-line front end: parses arguments, prints the decision, saves on ACCEPTED
```

Workflow of one request: CLI arguments go through validation (R1–R3), then
the core checks R4–R5 and decides. The CLI prints one line, and storage
saves only when the request is accepted. The core has no I/O, so the
shared test suite calls `register()` directly. Size: 196 lines in 5 modules.

### Build and run

```bash
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements-dev.txt   # runtime needs only the standard library
.venv/Scripts/python -m eventreg.cli "Dana Serikova" dana@example.com 2
.venv/Scripts/python -m eventreg.cli --list
.venv/Scripts/python -m pytest -q
```

### Working demonstration (real transcript, `docs/evidence/cli-demo.txt`)

```text
$ python -m eventreg.cli --list
Aigerim Sadykova               aigerim@example.com            3
Bolat Nurlanov                 bolat@example.com              2
Seats left: 5
$ python -m eventreg.cli 'Dana Serikova' dana@example.com 4
ACCEPTED: Registered (seats left: 1)
$ python -m eventreg.cli 'Erlan Testov' erlan@example.com 2
REJECTED: Not enough seats: 1 left (seats left: 1)
$ python -m eventreg.cli 'Erlan Testov' erlan@example.com abc
REJECTED: Seats must be a whole number from 1 to 4 (seats left: 1)
$ python -m eventreg.cli 'Erlan Testov' erlan@example.com 1
ACCEPTED: Registered (seats left: 0)
$ python -m eventreg.cli '  DANA S.' ' DANA@Example.com ' 1
REJECTED: This email is already registered (seats left: 0)
```

### AI prompts, edits and decisions

* **Prompt summary:** I gave Claude Code the Assignment #06 PDF and asked it to carry out the assignment on my laptop.
* **Decisions recorded during the work:**
  * chose a CLI over a web page, to keep the trust boundary small;
  * kept the runtime on the standard library only (no third-party runtime packages);
  * wrote the shared test suite before both implementations;
  * stored the list in a CSV file so the CLI keeps state between runs.
* **Substantive edits after review:**
  * strict seat parsing (F1, F2, F8);
  * required arguments (F3);
  * CSV formula escaping (F4);
  * damaged-file handling (F5, F6).

---

## Task 3: Low-code implementation (Microsoft Excel)

**Platform.** Microsoft Excel 16.0 desktop, already licensed on the laptop.
Nothing was purchased. The solution is the workbook
`lowcode/event_registration.xlsx`. It has three sheets: **Form** (input
cells, rule-check cells, outputs), **Registrations** (the accepted list)
and **Settings** (capacity 10, max seats 4).

**Configuration: 14 formula cells, no macros (.xlsx).**

| Cell | Purpose | Formula |
|------|---------|---------|
| F3 | trimmed name | `=TRIM(B3)` |
| F4 | normalised email | `=LOWER(TRIM(B4))` |
| F5 | R1 | `=AND(LEN(F3)>=2,LEN(F3)<=50)` |
| F6/F7 | `@` count, domain part | `=LEN(F4)-LEN(SUBSTITUTE(F4,"@",""))`, `=IFERROR(MID(F4,FIND("@",F4)+1,999),"")` |
| F8 | R2 | `=AND(F6=1,IFERROR(FIND("@",F4),0)>1,ISNUMBER(FIND(".",F7)),LEFT(F7,1)<>".",RIGHT(F7,1)<>".",ISERROR(FIND(" ",F4)))` |
| F9/F10 | seats value, R3 | `=IF(ISNUMBER(B5),B5,IFERROR(VALUE(TRIM(B5)),"invalid"))`, `=IF(ISNUMBER(F9),AND(F9=INT(F9),F9>=1,F9<=Settings!B2),FALSE)` |
| F11 | R4 | `=SUMPRODUCT(--(LOWER(TRIM(Registrations!B2:B500))=F4))>0` |
| F12/F13 | seats left now, R5 | `=Settings!B1-SUM(Registrations!C2:C500)`, `=IF(F10,F9<=F12,FALSE)` |
| B7 | status | `=IF(AND(F5,F8,F10,NOT(F11),F13),"ACCEPTED","REJECTED")` |
| B8 | message | nested `IF` over F5, F8, F10, F11, F13 in rule order |
| B9 | seats left after | `=IF(B7="ACCEPTED",F12-F9,F12)` |

Extra controls:

* B5 has Excel data validation (whole number 1–4).
* B3:B4 and the Registrations name/email columns use Text format, so a typed `=...` stays literal text (finding X2/X3).

**Screenshots (rendered by Excel itself, `docs/evidence/*.png`).**

![Excel form, request rejected for capacity](evidence/excel-form-rejected.png)

![Excel form, request accepted](evidence/excel-form-accepted.png)

![Registrations sheet after the accepted request](evidence/excel-registrations.png)

**Platform restrictions, workarounds, and labels for manual or simulated parts.**

* **Manual step (labelled).** Excel formulas cannot write to another sheet.
  Appending an accepted request to Registrations is a manual copy by the
  organiser. In the test driver, this copy is performed by
  `lowcode/run_cases_excel.py` in exactly the way a user would paste it.
  Every **decision** (status, message, seats left) is computed by Excel
  itself. The workaround with code would be a VBA macro or Power Automate,
  which were not used.
* **Build automation (disclosed).** The formulas were typed into Excel by
  `lowcode/build_workbook.py` through COM automation, so the build is
  repeatable. The script contains no decision logic. The workbook can be
  opened and edited visually.
* **Data validation is a UI aid only.** It blocks typing an invalid seat
  count in the Excel window, but not paste or automation. That is why the
  formulas re-check R3.
* **No simulated results.** No test result in this report is simulated or
  mocked.

---

## Task 4: Common test suite (10 cases, 22 steps, prepared before either implementation)

The cases are stored once in `tests/cases.json` (tag `baseline`) and run
against both implementations:

* **Python:** `pytest` (`tests/test_common_suite.py`).
* **Excel:** `lowcode/run_cases_excel.py`, which types each input into the real workbook and reads the cells Excel calculated.

The table below was generated by `scripts/compare.py` from those real runs.
Each result is shown as status / message / seats left.

| Step | Kind | Input (name, email, seats) | Expected | Code observed | Low-code observed | Code / Low-code |
|---|---|---|---|---|---|---|
| TC01.1 | normal | `'Dana Serikova', 'dana@example.com', 2` | ACCEPTED / Registered / 3 | ACCEPTED / Registered / 3 | ACCEPTED / Registered / 3 | Pass / Pass |
| TC02.1 | boundary: max seats, exact fill | `'Erlan Testov', 'erlan@example.com', 4` | ACCEPTED / Registered / 1 | ACCEPTED / Registered / 1 | ACCEPTED / Registered / 1 | Pass / Pass |
| TC02.2 |  | `'Farida Omarova', 'farida@example.com', 1` | ACCEPTED / Registered / 0 | ACCEPTED / Registered / 0 | ACCEPTED / Registered / 0 | Pass / Pass |
| TC03.1 | boundary: seats 0 and 5 | `'Dana Serikova', 'dana@example.com', 0` | REJECTED / Seats must be a whole number from 1 to 4 / 5 | REJECTED / Seats must be a whole number from 1 to 4 / 5 | REJECTED / Seats must be a whole number from 1 to 4 / 5 | Pass / Pass |
| TC03.2 |  | `'Dana Serikova', 'dana@example.com', 5` | REJECTED / Seats must be a whole number from 1 to 4 / 5 | REJECTED / Seats must be a whole number from 1 to 4 / 5 | REJECTED / Seats must be a whole number from 1 to 4 / 5 | Pass / Pass |
| TC04.1 | invalid input: non-numeric and decimal seats | `'Dana Serikova', 'dana@example.com', 'abc'` | REJECTED / Seats must be a whole number from 1 to 4 / 5 | REJECTED / Seats must be a whole number from 1 to 4 / 5 | REJECTED / Seats must be a whole number from 1 to 4 / 5 | Pass / Pass |
| TC04.2 |  | `'Dana Serikova', 'dana@example.com', 2.5` | REJECTED / Seats must be a whole number from 1 to 4 / 5 | REJECTED / Seats must be a whole number from 1 to 4 / 5 | REJECTED / Seats must be a whole number from 1 to 4 / 5 | Pass / Pass |
| TC05.1 | invalid input: email | `'Dana Serikova', 'dana.example.com', 2` | REJECTED / Invalid email address / 5 | REJECTED / Invalid email address / 5 | REJECTED / Invalid email address / 5 | Pass / Pass |
| TC05.2 |  | `'Dana Serikova', 'dana@example', 2` | REJECTED / Invalid email address / 5 | REJECTED / Invalid email address / 5 | REJECTED / Invalid email address / 5 | Pass / Pass |
| TC05.3 |  | `'Dana Serikova', 'da na@example.com', 2` | REJECTED / Invalid email address / 5 | REJECTED / Invalid email address / 5 | REJECTED / Invalid email address / 5 | Pass / Pass |
| TC06.1 | invalid input: name, and error priority | `'   ', 'x@example.com', 1` | REJECTED / Name must be 2-50 characters / 5 | REJECTED / Name must be 2-50 characters / 5 | REJECTED / Name must be 2-50 characters / 5 | Pass / Pass |
| TC06.2 |  | `'D', 'bad-email', 9` | REJECTED / Name must be 2-50 characters / 5 | REJECTED / Name must be 2-50 characters / 5 | REJECTED / Name must be 2-50 characters / 5 | Pass / Pass |
| TC07.1 | repeated operation: duplicate, case and spaces | `'Dana Serikova', 'dana@example.com', 1` | ACCEPTED / Registered / 4 | ACCEPTED / Registered / 4 | ACCEPTED / Registered / 4 | Pass / Pass |
| TC07.2 |  | `'Dana Serikova', 'dana@example.com', 1` | REJECTED / This email is already registered / 4 | REJECTED / This email is already registered / 4 | REJECTED / This email is already registered / 4 | Pass / Pass |
| TC07.3 |  | `'Aigerim S.', '  AIGERIM@Example.COM ', 1` | REJECTED / This email is already registered / 4 | REJECTED / This email is already registered / 4 | REJECTED / This email is already registered / 4 | Pass / Pass |
| TC08.1 | error feedback: capacity, then recovery | `'Dana Serikova', 'dana@example.com', 4` | ACCEPTED / Registered / 1 | ACCEPTED / Registered / 1 | ACCEPTED / Registered / 1 | Pass / Pass |
| TC08.2 |  | `'Erlan Testov', 'erlan@example.com', 2` | REJECTED / Not enough seats: 1 left / 1 | REJECTED / Not enough seats: 1 left / 1 | REJECTED / Not enough seats: 1 left / 1 | Pass / Pass |
| TC08.3 |  | `'Erlan Testov', 'erlan@example.com', 1` | ACCEPTED / Registered / 0 | ACCEPTED / Registered / 0 | ACCEPTED / Registered / 0 | Pass / Pass |
| TC09.1 | boundary: name length 2 and 51 | `'Al', 'al@example.com', 1` | ACCEPTED / Registered / 4 | ACCEPTED / Registered / 4 | ACCEPTED / Registered / 4 | Pass / Pass |
| TC09.2 |  | `'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA', 'long@example.com', 1` | REJECTED / Name must be 2-50 characters / 4 | REJECTED / Name must be 2-50 characters / 4 | REJECTED / Name must be 2-50 characters / 4 | Pass / Pass |
| TC10.1 | invalid input: empty seats; digits typed as text | `'Dana Serikova', 'dana@example.com', ''` | REJECTED / Seats must be a whole number from 1 to 4 / 5 | REJECTED / Seats must be a whole number from 1 to 4 / 5 | REJECTED / Seats must be a whole number from 1 to 4 / 5 | Pass / Pass |
| TC10.2 |  | `'Dana Serikova', 'dana@example.com', '3'` | ACCEPTED / Registered / 2 | ACCEPTED / Registered / 2 | ACCEPTED / Registered / 2 | Pass / Pass |

Cases passed: code 10/10, low-code 10/10. Steps: 22.

Both implementations pass every case. Both runs used the final versions.
The first versions (tags `code-v1` and `lowcode-v1`) also passed 10/10
(`docs/evidence/before-review-pytest.txt`, `excel-results-v1.json`). The
defects found later lie **outside** the shared suite; see Task 5.

---

## Task 5: Agentic code review

**Procedure.**

* **Read-only review first.** Claude Code was asked to review the Python implementation at tag `code-v1` without changing files.
* **Verification.** Each candidate was then reproduced by `scripts/verify_findings.py`, which runs in temporary folders and changes nothing in the repository. Output before the fixes: `docs/evidence/review-verification-before.txt`. Output after: `review-verification-after.txt`.
* **Same probes on Excel.** The same ideas were probed on the Excel workbook (`lowcode/probe_excel.py`, `excel-exploratory*.txt`).

| ID | Candidate finding | Area | Classification | Evidence (code location / reproduction) | Action |
|----|-------------------|------|----------------|------------------------------------------|--------|
| F1 | Seats `"nan"` leaks a raw Python error as the message | Correctness, failure handling (AC6) | **Confirmed** | `validation.py:30` (`int(seats)`); result `REJECTED / cannot convert float NaN to integer` | **Fixed** |
| F2 | Seats `"inf"` crashes with `OverflowError` | Correctness, failure handling | **Confirmed** | same line; `CRASH: OverflowError ... at eventreg\validation.py:30` | **Fixed** |
| F3 | Missing CLI arguments: name becomes the literal text `"None"` | Correctness | **Confirmed** | `validation.py` `str(raw)`; `register(None, "x@example.com", 1)` gave ACCEPTED with name `'None'` | **Fixed** (name rule + CLI requires arguments) |
| F4 | Name starting with `=` is written raw to `registrations.csv` (CSV/formula injection when opened in a spreadsheet) | Security | **Confirmed** | `storage.save`; CSV line `"=HYPERLINK(""http://example.invalid"",""Click"")",eve@example.com,1` | **Fixed** (prefix `'`, round-trip safe) |
| F5 | Damaged CSV (seats `two`) crashes every CLI call with a traceback | Failure handling | **Confirmed** | `storage.py:13` `int(r["seats"])`; `ValueError: invalid literal for int()` | **Fixed** (clear message, exit 2, file untouched) |
| F6 | Header-only CSV silently brings the sample data back | Correctness | **Confirmed** | `cli.py` `load(...) or SAMPLE`; `--list` showed Aigerim and Bolat | **Fixed** with F5 (`None` means no file) |
| F7 | Email `a@b..com` (double dot) is accepted | Correctness | **Unsupported as a defect** | Rule R2 does not forbid it; both implementations accept it identically. Recorded as a limitation of the rule. | none |
| F8 | Boolean `True` counts as 1 seat | Correctness (API only) | **Confirmed** | `float(True) == 1.0`; ACCEPTED. The CLI cannot pass a boolean. | **Fixed** with F1 |
| F9 | Terminal escape codes in a name are printed raw by `--list` | Security (low) | **Confirmed** | name `\x1b[31mRED\x1b[0m` stored and printed with ESC byte | Not fixed (residual, low) |
| F10 | Two CLI runs at the same time can overwrite each other's save | Correctness | **Plausible / unverified** | read-modify-write without a file lock in `cli.py`; not reproduced | Not fixed (residual) |
| F11 | Inner spaces in names differ: Excel `TRIM` collapses them, Python `strip` keeps them | Consistency | **Confirmed** | Python stores `'Dana   Serikova'`; Excel F3 shows `'Dana Serikova'` (X1). Decisions are equal. | Documented; contract wording ambiguous |

**Fix verification.**

* `tests/test_review_fixes.py` adds 23 regression tests.
* Run against tag `code-v1`, **16 failed and 7 passed**. The passing ones check behaviour that must not change.
* After the fixes, **33/33 tests pass** (`docs/evidence/fix-verification.txt`).
* The shared suite still passes 10/10 in both implementations.

---

## Task 6: Security assessment

### Threat model

| Element | Content |
|---------|---------|
| Assets | Registration list (names and emails would be personal data in real use); integrity of the seat count; `registrations.csv`; the shared workbook; the developer laptop the AI agent works on. |
| Trust boundaries | (1) user input → validation; (2) `registrations.csv` → spreadsheet apps that open it; (3) workbook file → anyone it is shared with (email, OneDrive link); (4) AI agent ↔ laptop shell and files. |
| Attack surfaces | CLI arguments; CSV data file; Excel input cells B3:B5; Registrations sheet; shared file links; text the agent reads (PDF, repository files). |
| Likely misuse | Overbooking; registering twice with case or space tricks; formula injection (`=HYPERLINK(...)`) in a name; editing the CSV to break the app; sharing the workbook publicly and exposing all emails; prompt injection hidden in files the agent reads. |

### Checklist

| Check | Code-based (Python) | Low-code (Excel) |
|-------|---------------------|------------------|
| Input validation | R1–R3 in `validation.py`; strict seats parsing after F1/F2/F8 | Formula rule cells; data validation on B5 (UI only) |
| Injection / XSS | No SQL, no HTML output, so no XSS surface. CSV formula injection **found and fixed** (F4). | Formula injection: a typed `=HYPERLINK(...)` was **executed** as a formula and accepted as name "Click" (X3). **Fixed** by Text format; now stored literally (`excel-exploratory-after.txt`). |
| Output handling | One fixed message per decision; terminal escape codes not filtered (F9, residual) | Only formula outputs shown; no `#VALUE!` seen in any test (AC6) |
| Failure handling | Damaged file gives a clear error, no traceback (F5) | Errors caught with `IFERROR`/`ISNUMBER` |
| Permissions / sharing | Local file with OS user permissions; no network | Anyone with the file can read and edit all rows and formulas; no per-cell access control unless sheet protection is added. Public sharing would expose the list. |
| Secrets | None needed. `git grep` for keys and passwords: none. | None in the workbook |
| Macros / code execution | n/a | `.xlsx` format, macros impossible |

### SAST, DAST and SCA

* **SAST (static source inspection).**
  * `bandit -q -r eventreg lowcode`: no issues.
  * `ruff check` (E, F, W, B): clean.
  * Manual review is in Task 5.
* **DAST (safe runtime checks).** The local application only, which I am authorised to test, was run with hostile and edge inputs:
  * `nan`, `inf`, booleans;
  * formula payloads;
  * terminal escape codes;
  * a damaged CSV;
  * missing arguments.

  The Python side is in `verify_findings.py` and the Excel side in `probe_excel.py`. No external system was scanned.
* **SCA (dependency review).**
  * The runtime has **no third-party dependencies**.
  * `pip-audit -r requirements-dev.txt` found **pytest 8.3.4: PYSEC-2026-1845** (fix 9.0.3). The dev dependency was upgraded to 9.0.3, the suite re-ran with 33 passed, and pip-audit now reports no known vulnerabilities (`security-checks-before-sca-fix.txt`, `final-checks.txt`).
  * Excel: the "dependency" is the Office installation itself. Its patch level was not audited.

### Agent tool permissions and prompt-injection exposure

* **Permissions.** Claude Code ran in my user account with shell access, file read/write, Excel automation and network access (package index, PyPI vulnerability database).
* **Controls in place:**
  * all work in a new folder;
  * every change committed separately so each diff can be reviewed;
  * the review step was read-only;
  * the GitHub push needed my explicit approval;
  * no credentials were given to the agent.
* **Prompt-injection exposure.** The agent read the assignment PDF, repository files and command output. Hidden instructions in such content could try to make it run commands. The mitigations are human approval for outward actions (push, publishing) and reviewing diffs before submission.
* **Residual risk.** The agent's shell access is broad. A stricter setup would use a permission allowlist.

---

## Task 7: Comparison of the two approaches

### Measured time (from `docs/timelog.md`, real clock times, minute resolution)

Both implementations were produced by the AI agent. The times below are
therefore agent working times. They are short and not comparable to manual
human effort, but they were measured the same way for both approaches.

| Phase | Code-based (Python) | Low-code (Excel) |
|-------|---------------------|------------------|
| Setup | ≈1 min (venv, test tools) | ≈1 min (Excel automation library) |
| Implementation | ≈1 min | <1 min (14 formulas typed by script) |
| Debugging | 0 (10/10 on first run) | ≈1 min (Excel rejected automation calls while busy, so a retry helper was added) |
| Testing | <1 min (`pytest`, 0.1 s) | <1 min (Excel driver, 5.0 s per full run including Excel start-up) |
| Review fixes | ≈3 min (4 fixes, 23 tests) | ≈1 min (1 configuration fix) |

### Comparison matrix

| Criterion | Code-based (Python) | Low-code (Excel) | Evidence |
|-----------|---------------------|------------------|----------|
| Shared test cases passed | 10/10 (22/22 steps) | 10/10 (22/22 steps) | test table above |
| Exploratory edge inputs | v1 crashed or leaked on `inf`/`nan` (F1, F2); fixed | No crash on `nan`/`inf`/booleans (X4–X7) | `review-verification-*.txt`, `excel-exploratory.txt` |
| Automated regression tests | 33 pytest tests, run in 0.1 s | Needs an external driver script; no native unit tests | `final-checks.txt` |
| Customization | Full control (CLI, storage, messages, any rule) | Limited: cannot append rows without a manual step or macro; text/number conversion depends on locale (`VALUE`) | Task 3 restrictions |
| Maintainability | 196 lines in 5 modules; readable git diffs | 14 formula cells, 5-level nested `IF`; `.xlsx` is binary, so git diffs are unreadable; rebuilt by script | repository |
| Security controls | Validation, CSV escaping, clear failure handling; SAST/SCA tools apply | Formula injection on by default (fixed by Text format); data validation bypassable by paste; no access control on a shared file | Task 6 |
| Portability / versioning | Any OS with Python 3; plain text in git | Needs Microsoft Excel (Windows/Mac/web); versions are whole binary files | |
| Cost | Free | Requires an Office licence (already present; nothing bought) | |

### Selection

**I would select the code-based implementation for this feature.** Both
pass the same 10 cases, so the decision rests on the other evidence:

* the feature needs **state that updates automatically**, and Excel needs a manual step for that;
* it needs **regression tests** that run in a fraction of a second;
* it needs **security controls** that cannot be bypassed by pasting into a cell.

The Excel version is still useful. It suits a one-off event run by one
organiser, as a transparent prototype in which every rule is visible in a
cell, or as a fallback when Python is not available.

---

## Task 8: Final engineering decision

**Confirmed defects and fixes.**

* **Python:** F1, F2, F3, F4, F5, F6 and F8 were confirmed and fixed, each with regression tests.
* **Excel:** formula injection in input cells (X2/X3) was confirmed and fixed by configuration.
* **Dependencies:** the dev dependency pytest had a known vulnerability and was upgraded.

**Remaining limitations and residual security risks.**

* **F9:** terminal escape codes are printed raw (low).
* **F10:** concurrent CLI runs can lose an update, because there is no file locking.
* **F7:** the email rule is deliberately simple and accepts addresses such as `a@b..com`.
* **F11:** the two implementations normalise inner spaces in names differently.
* **Excel:**
  * appending a registration is a manual step;
  * anyone with the file can edit formulas and data;
  * public sharing would expose all emails.
* **Personal data:** real use would put personal data in a plain CSV file with no access control.

**Release decision: Ready with conditions** for the code-based version.
All 33 tests and all 10 shared cases pass. Lint, SAST and SCA are clean.
Every confirmed medium-impact defect is fixed. The conditions:

1. single-organiser use only (F10);
2. invented or consented data only, with the CSV kept private;
3. the email rule is accepted as simple.

The Excel version is ready with the same conditions, plus a documented
manual append step and a private workbook.

**Reflection (153 words).** Claude Code (Claude Opus 5.5) produced both
implementations, the review and the security checks quickly. Its most useful
contribution was the read-only review followed by small probe scripts. They
turned suspicions into reproducible evidence, for example the `inf` crash
and the CSV formula injection. Several of its first steps were weak and had
to be corrected:

* its first edit of the CSV escaping wrote raw tab and carriage-return characters into the source file, which broke the module;
* one hand-written time-log entry contradicted the recorded timestamps and had to be fixed;
* the shared test suite passed 10/10 in both implementations while real defects remained, because the suite did not cover inputs such as `inf` or formula text.

This showed that a passing suite is not proof of correctness. Human
verification therefore meant re-running the tests and probes, reading each
commit's diff, and comparing the Excel cells with the contract by eye.

**Next improvement I would prioritise:** replace the CSV file with a
single shared store that has locking, such as SQLite with a unique email
constraint. That removes the concurrency risk (F10) and enforces R4 in the
data layer as well.

---

## Appendix A: AI-use record

| Item | Record |
|------|--------|
| Tool and date | Claude Code (CLI) with Claude Opus 5.5, 30 November 2026, on my laptop |
| Prompt summary | Shared the Assignment #06 PDF and asked Claude Code to carry out the assignment. Later answered its questions about my group and publishing the code to GitHub. |
| Output used | Feature contract, test cases, Python package and tests, Excel workbook and its build/test scripts, review probes, security checks, this report |
| Problems found in AI output | Raw control characters written into `storage.py` (fixed before commit); an inconsistent hand-written time-log row (fixed); ruff line-length errors (fixed); first workbook build failed when Excel was busy (retry helper added) |
| Changes made | Listed per commit in the repository history (`git log`), tags `baseline` → `code-v1` → `lowcode-v1` → `final` |
| Verification sources | `docs/evidence/` logs (pytest, ruff, bandit, pip-audit, Excel runs, probes), Excel-rendered screenshots, git diffs |
| Division of work | Claude Code executed the steps. My role is to review, verify and approve the results, as the course allows full use of AI while the student remains responsible for accuracy. |

## Appendix B: evidence files

| File | Content |
|------|---------|
| `docs/FEATURE.md`, `tests/cases.json` | Contract and shared suite (baseline) |
| `docs/evidence/test-table.md`, `excel-results.json` | Generated test table; raw Excel observations |
| `docs/evidence/cli-demo.txt`, `excel-*.png` | Demonstrations of both implementations |
| `docs/evidence/review-verification-before.txt` / `-after.txt` | Review probes before and after fixes |
| `docs/evidence/fix-verification.txt` | Regression tests on old code vs new code |
| `docs/evidence/excel-exploratory.txt` / `-after.txt` | Excel probes before and after the Text-format fix |
| `docs/evidence/security-checks-before-sca-fix.txt`, `final-checks.txt` | SAST/SCA and test logs |
| `docs/timelog.md` | Phase timestamps |
