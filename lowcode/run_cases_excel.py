"""Runs the shared cases.json against the Excel workbook and records what Excel shows.

For each step the driver does what a user would do in the workbook:
1. reset the Registrations sheet to the sample data (once per case),
2. type name, email and seats into Form!B3:B5,
3. let Excel recalculate and read Form!B7:B9 (status, message, seats left),
4. if the status is ACCEPTED, append the trimmed name, normalised email and
   seats to the next free row of Registrations. In the workbook this append
   is a manual copy step by the organiser; Excel itself has no "save" action
   without macros. It is labelled as a manual step in the report.

All decisions come from Excel's own formulas; nothing here decides a result.
Output: docs/evidence/excel-results.json
"""

import json
import pathlib
import sys

import win32com.client

ROOT = pathlib.Path(__file__).resolve().parent.parent
WB = ROOT / "lowcode" / "event_registration.xlsx"
OUT = ROOT / "docs" / "evidence" / "excel-results.json"
DATA = json.loads((ROOT / "tests" / "cases.json").read_text("utf-8"))


def norm(v):
    if isinstance(v, float) and v.is_integer():
        return int(v)
    return v


def main():
    xl = win32com.client.DispatchEx("Excel.Application")
    xl.Visible = False
    xl.DisplayAlerts = False
    results = []
    try:
        wb = xl.Workbooks.Open(str(WB))
        form, regs = wb.Worksheets("Form"), wb.Worksheets("Registrations")
        for case in DATA["cases"]:
            regs.Range("A2:C500").ClearContents()
            for i, r in enumerate(DATA["initial"], start=2):
                regs.Range(f"A{i}:C{i}").Value = (r["name"], r["email"], r["seats"])
            observed = []
            for step in case["steps"]:
                form.Range("B3").Value = step["name"]
                form.Range("B4").Value = step["email"]
                if step["seats"] == "":
                    form.Range("B5").ClearContents()
                else:
                    form.Range("B5").Value = step["seats"]
                xl.Calculate()
                out = [norm(form.Range(c).Value) for c in ("B7", "B8", "B9")]
                observed.append(out)
                if out[0] == "ACCEPTED":
                    row = 2
                    while regs.Range(f"A{row}").Value not in (None, ""):
                        row += 1
                    regs.Range(f"A{row}:C{row}").Value = (
                        form.Range("F3").Value, form.Range("F4").Value,
                        norm(form.Range("F9").Value))
            results.append({"id": case["id"], "observed": observed,
                            "expected": [s["expect"] for s in case["steps"]]})
        wb.Close(False)  # leave the saved workbook untouched
    finally:
        xl.Quit()
    OUT.write_text(json.dumps(results, indent=1, ensure_ascii=False), "utf-8")
    passed = sum(r["observed"] == r["expected"] for r in results)
    for r in results:
        mark = "PASS" if r["observed"] == r["expected"] else "FAIL"
        print(r["id"], mark, r["observed"] if mark == "FAIL" else "")
    print(f"{passed}/{len(results)} cases passed in Excel")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
