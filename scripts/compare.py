"""Builds the common test table from real runs of both implementations.

Python results are produced here by calling register(); Excel results are read
from docs/evidence/excel-results.json written by lowcode/run_cases_excel.py.
"""

import copy
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from eventreg.core import Event, register  # noqa: E402

DATA = json.loads((ROOT / "tests" / "cases.json").read_text("utf-8"))
EXCEL = {r["id"]: r for r in json.loads(
    (ROOT / "docs" / "evidence" / "excel-results.json").read_text("utf-8"))}


def fmt(r):
    return f"{r[0]} / {r[1]} / {r[2]}"


rows, code_pass, low_pass = [], 0, 0
for case in DATA["cases"]:
    s = DATA["settings"]
    ev = Event(s["capacity"], s["max_seats"], copy.deepcopy(DATA["initial"]))
    c_ok = l_ok = True
    for i, step in enumerate(case["steps"], start=1):
        d = register(ev, step["name"], step["email"], step["seats"])
        code = [d.status, d.message, d.seats_left]
        low = EXCEL[case["id"]]["observed"][i - 1]
        c_ok &= code == step["expect"]
        l_ok &= low == step["expect"]
        inp = f'{step["name"]!r}, {step["email"]!r}, {step["seats"]!r}'
        rows.append(f'| {case["id"]}.{i} | {case["kind"] if i == 1 else ""} | '
                    f'`{inp}` | {fmt(step["expect"])} | {fmt(code)} | {fmt(low)} | '
                    f'{"Pass" if code == step["expect"] else "Fail"} / '
                    f'{"Pass" if low == step["expect"] else "Fail"} |')
    code_pass += c_ok
    low_pass += l_ok

out = ["| Step | Kind | Input (name, email, seats) | Expected | Code observed | "
       "Low-code observed | Code / Low-code |",
       "|---|---|---|---|---|---|---|", *rows, "",
       f"Cases passed: code {code_pass}/{len(DATA['cases'])}, "
       f"low-code {low_pass}/{len(DATA['cases'])}. "
       f"Steps: {len(rows)}."]
(ROOT / "docs" / "evidence" / "test-table.md").write_text("\n".join(out) + "\n", "utf-8")
print(out[-1])
