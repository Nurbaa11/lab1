"""Exports pictures of the real Excel sheets (rendered by Excel) for the report."""

import pathlib
import time

import win32com.client

ROOT = pathlib.Path(__file__).resolve().parent.parent
WB = ROOT / "lowcode" / "event_registration.xlsx"
EV = ROOT / "docs" / "evidence"


def export(ws, address, out):
    rng = ws.Range(address)
    for _ in range(20):
        try:
            rng.CopyPicture(1, 2)  # xlScreen, xlBitmap
            break
        except Exception:
            time.sleep(0.3)
    co = ws.ChartObjects().Add(0, 0, rng.Width + 4, rng.Height + 4)
    co.Activate()
    time.sleep(0.5)
    co.Chart.Paste()
    time.sleep(0.5)
    co.Chart.Export(str(out))
    co.Delete()
    print("saved", out.name)


xl = win32com.client.DispatchEx("Excel.Application")
xl.Visible = True
xl.DisplayAlerts = False
try:
    wb = xl.Workbooks.Open(str(WB))
    form, regs = wb.Worksheets("Form"), wb.Worksheets("Registrations")
    regs.Range("A4:C4").Value = ("Dana Serikova", "dana@example.com", 4)
    form.Columns("A").ColumnWidth = 12
    form.Columns("C:D").ColumnWidth = 3
    form.Columns("F").ColumnWidth = 22
    form.Activate()
    form.Range("B3:B5").Value = (("Erlan Testov",), ("erlan@example.com",), (2,))
    xl.Calculate()
    export(form, "A1:F13", EV / "excel-form-rejected.png")
    form.Range("B5").Value = 1
    xl.Calculate()
    export(form, "A1:F13", EV / "excel-form-accepted.png")
    regs.Activate()
    export(regs, "A1:C5", EV / "excel-registrations.png")
    wb.Close(False)
finally:
    xl.Quit()
