"""Builds lowcode/event_registration.xlsx in Microsoft Excel.

The low-code solution is the workbook itself: inputs, rule cells and outputs
are ordinary Excel cells and formulas that a user can open and edit visually.
This script only types those formulas into Excel through COM automation so
the build is repeatable. It contains no decision logic of its own.
"""

import json
import pathlib
import time

import pywintypes
import win32com.client

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "lowcode" / "event_registration.xlsx"
DATA = json.loads((ROOT / "tests" / "cases.json").read_text("utf-8"))

FORM_LABELS = [
    ("A1", "Python Workshop: registration check (low-code, Excel formulas)"),
    ("A3", "Name"), ("A4", "Email"), ("A5", "Seats"),
    ("A7", "Status"), ("A8", "Message"), ("A9", "Seats left"),
    ("E2", "Rule checks (formulas)"),
    ("E3", "Trimmed name"), ("E4", "Normalised email"), ("E5", "R1 name ok"),
    ("E6", "@ count"), ("E7", "Domain part"), ("E8", "R2 email ok"),
    ("E9", "Seats value"), ("E10", "R3 seats ok"), ("E11", "R4 duplicate"),
    ("E12", "Seats left now"), ("E13", "R5 capacity ok"),
]

FORMULAS = {
    "F3": '=TRIM(B3)',
    "F4": '=LOWER(TRIM(B4))',
    "F5": '=AND(LEN(F3)>=2,LEN(F3)<=50)',
    "F6": '=LEN(F4)-LEN(SUBSTITUTE(F4,"@",""))',
    "F7": '=IFERROR(MID(F4,FIND("@",F4)+1,999),"")',
    "F8": ('=AND(F6=1,IFERROR(FIND("@",F4),0)>1,ISNUMBER(FIND(".",F7)),'
           'LEFT(F7,1)<>".",RIGHT(F7,1)<>".",ISERROR(FIND(" ",F4)))'),
    "F9": '=IF(ISNUMBER(B5),B5,IFERROR(VALUE(TRIM(B5)),"invalid"))',
    "F10": '=IF(ISNUMBER(F9),AND(F9=INT(F9),F9>=1,F9<=Settings!B2),FALSE)',
    "F11": '=SUMPRODUCT(--(LOWER(TRIM(Registrations!B2:B500))=F4))>0',
    "F12": '=Settings!B1-SUM(Registrations!C2:C500)',
    "F13": '=IF(F10,F9<=F12,FALSE)',
    "B7": '=IF(AND(F5,F8,F10,NOT(F11),F13),"ACCEPTED","REJECTED")',
    "B8": ('=IF(NOT(F5),"Name must be 2-50 characters",'
           'IF(NOT(F8),"Invalid email address",'
           'IF(NOT(F10),"Seats must be a whole number from 1 to 4",'
           'IF(F11,"This email is already registered",'
           'IF(NOT(F13),"Not enough seats: "&F12&" left","Registered")))))'),
    "B9": '=IF(B7="ACCEPTED",F12-F9,F12)',
}


def retry(fn, tries=40):
    """Excel sometimes rejects a COM call while busy (RPC_E_CALL_REJECTED)."""
    for _ in range(tries):
        try:
            return fn()
        except pywintypes.com_error as err:
            if err.args[0] != -2147418111:
                raise
            time.sleep(0.25)
    return fn()


def build():
    xl = win32com.client.DispatchEx("Excel.Application")
    xl.Visible = False
    xl.DisplayAlerts = False
    try:
        wb = xl.Workbooks.Add()
        while wb.Worksheets.Count < 3:
            wb.Worksheets.Add(After=wb.Worksheets(wb.Worksheets.Count))
        form, regs, settings = (wb.Worksheets(i) for i in (1, 2, 3))
        form.Name, regs.Name, settings.Name = "Form", "Registrations", "Settings"

        settings.Range("A1").Value = "Capacity"
        settings.Range("B1").Value = DATA["settings"]["capacity"]
        settings.Range("A2").Value = "Max seats per request"
        settings.Range("B2").Value = DATA["settings"]["max_seats"]

        for col, head in zip("ABC", ("Name", "Email", "Seats")):
            regs.Range(f"{col}1").Value = head
        for i, r in enumerate(DATA["initial"], start=2):
            regs.Range(f"A{i}").Value = r["name"]
            regs.Range(f"B{i}").Value = r["email"]
            regs.Range(f"C{i}").Value = r["seats"]

        for cell, text in FORM_LABELS:
            form.Range(cell).Value = text
        for cell, formula in FORMULAS.items():
            form.Range(cell).Formula = formula

        # Visual aids for a human user; data validation only applies to typing
        # in the Excel UI, not to values written by automation.
        form.Range("A1").Font.Bold = True
        form.Range("A1").Font.Size = 14
        form.Range("B3:B5").Interior.Color = 0xCCFFFF  # light yellow inputs
        # Text format: a name typed as "=..." stays literal text instead of
        # being run as a formula (exploratory finding X2/X3).
        retry(lambda: setattr(form.Range("B3:B4"), "NumberFormat", "@"))
        retry(lambda: setattr(regs.Range("A2:B500"), "NumberFormat", "@"))
        form.Range("B7:B9").Font.Bold = True
        form.Range("E2").Font.Bold = True
        dv = form.Range("B5").Validation
        retry(dv.Delete)
        retry(lambda: dv.Add(Type=1, AlertStyle=1, Operator=1,
                             Formula1="1", Formula2="4"))  # whole number 1-4
        retry(lambda: setattr(dv, "ErrorMessage",
                              "Seats must be a whole number from 1 to 4"))
        for ws in (form, regs, settings):
            ws.Columns("A:F").AutoFit()
        form.Columns("B").ColumnWidth = 42

        OUT.unlink(missing_ok=True)
        wb.SaveAs(str(OUT), FileFormat=51)  # .xlsx, no macros
        wb.Close(False)
    finally:
        xl.Quit()
    print(f"saved {OUT}")


if __name__ == "__main__":
    build()
