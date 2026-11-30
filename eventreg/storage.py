"""CSV persistence for the registration list (so the CLI keeps state between runs)."""

import csv
import os

FIELDS = ["name", "email", "seats"]

# A cell starting with one of these is run as a formula when the CSV is opened
# in a spreadsheet (CSV/formula injection, review finding F4, OWASP guidance).
_FORMULA_START = ("=", "+", "-", "@", "\t", "\r")


class CorruptDataError(Exception):
    """The registrations file cannot be read (review finding F5)."""


def _escape(text):
    return "'" + text if text.startswith(_FORMULA_START) else text


def _unescape(text):
    if text.startswith("'") and text[1:].startswith(_FORMULA_START):
        return text[1:]
    return text


def load(path):
    if not os.path.exists(path):
        return None  # no file yet: caller uses the sample data
    with open(path, newline="", encoding="utf-8") as f:
        rows = []
        for line_no, r in enumerate(csv.DictReader(f), start=2):
            try:
                rows.append({"name": _unescape(r["name"]), "email": r["email"],
                             "seats": int(r["seats"])})
            except (KeyError, TypeError, ValueError):
                raise CorruptDataError(f"{path}, line {line_no}") from None
        return rows


def save(path, registrations):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        for r in registrations:
            writer.writerow({**r, "name": _escape(r["name"])})
