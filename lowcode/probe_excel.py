"""Exploratory checks on the Excel workbook (outside the 10-case suite)."""

import pathlib

import win32com.client

WB = pathlib.Path(__file__).resolve().parent / "event_registration.xlsx"
PROBES = [
    ("X1 inner spaces in name", "Dana   Serikova", "dana@example.com", 1),
    ("X2 name typed as formula =1+1", "=1+1", "dana@example.com", 1),
    ("X3 name typed as =HYPERLINK(...)", '=HYPERLINK("http://example.invalid","Click")',
     "eve@example.com", 1),
    ("X4 seats text 'nan'", "Dana Serikova", "dana@example.com", "nan"),
    ("X5 seats text 'inf'", "Dana Serikova", "dana@example.com", "inf"),
    ("X6 seats text '2.5' (locale decimal)", "Dana Serikova", "dana@example.com", "2.5"),
    ("X7 seats TRUE (boolean)", "Dana Serikova", "dana@example.com", True),
    ("X8 email a@b..com", "Dana Serikova", "a@b..com", 1),
]

xl = win32com.client.DispatchEx("Excel.Application")
xl.Visible = False
xl.DisplayAlerts = False
try:
    wb = xl.Workbooks.Open(str(WB))
    f = wb.Worksheets("Form")
    for title, name, email, seats in PROBES:
        f.Range("B3").Formula = name if str(name).startswith("=") else name
        f.Range("B4").Value = email
        f.Range("B5").Value = seats
        xl.Calculate()
        print(f"--- {title}")
        print(f"    B3 shows {f.Range('B3').Text!r}; trimmed name F3={f.Range('F3').Value!r}")
        print(f"    seats value F9={f.Range('F9').Value!r}")
        print(f"    result: {f.Range('B7').Value} | {f.Range('B8').Value} | {f.Range('B9').Value}")
    wb.Close(False)
finally:
    xl.Quit()
