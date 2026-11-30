"""Reproduces each candidate finding of the agentic review against the Python code.

Run from the repository root:  .venv/Scripts/python scripts/verify_findings.py
Every probe works in a temporary directory; nothing in the repository changes.
"""

import contextlib
import io
import os
import subprocess
import sys
import tempfile
import traceback

sys.path.insert(0, os.getcwd())

from eventreg import storage  # noqa: E402
from eventreg.core import Event, register  # noqa: E402

SAMPLE = [{"name": "Aigerim Sadykova", "email": "aigerim@example.com", "seats": 3},
          {"name": "Bolat Nurlanov", "email": "bolat@example.com", "seats": 2}]


def event():
    return Event(10, 4, [dict(r) for r in SAMPLE])


def probe(fid, title, fn):
    print(f"--- {fid}: {title}")
    try:
        print("    result:", fn())
    except Exception as err:  # we want to see crashes, not hide them
        print("    CRASH:", type(err).__name__, err)
        tb = traceback.extract_tb(err.__traceback__)[-1]
        print(f"    at {os.path.relpath(tb.filename)}:{tb.lineno}")


def cli(args, cwd):
    r = subprocess.run([sys.executable, "-m", "eventreg.cli", *args], cwd=cwd,
                       capture_output=True, text=True, encoding="utf-8",
                       env={**os.environ, "PYTHONPATH": os.getcwd()})
    return r.returncode, (r.stdout + r.stderr).strip()


def main():
    probe("F1", "seats 'nan' via register()",
          lambda: register(event(), "Dana Serikova", "dana@example.com", "nan"))
    probe("F2", "seats 'inf' via register()",
          lambda: register(event(), "Dana Serikova", "dana@example.com", "inf"))
    probe("F8", "seats True (bool) via register()",
          lambda: register(event(), "Dana Serikova", "dana@example.com", True))
    probe("F7", "email 'a@b..com' (double dot in domain)",
          lambda: register(event(), "Dana Serikova", "a@b..com", 1))

    with tempfile.TemporaryDirectory() as d:
        probe("F3", "CLI with no arguments", lambda: cli([], d))
        probe("F3b", "registrations.csv after the no-argument run exists?",
              lambda: os.path.exists(os.path.join(d, "registrations.csv")))

    with tempfile.TemporaryDirectory() as d:
        payload = '=HYPERLINK("http://example.invalid","Click")'
        probe("F4", "CLI name starting with '=' is accepted",
              lambda: cli([payload, "eve@example.com", "1"], d))
        probe("F4b", "raw cell written to registrations.csv",
              lambda: [ln for ln in open(os.path.join(d, "registrations.csv"),
                                         encoding="utf-8") if "eve@" in ln])

    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "registrations.csv")
        with open(path, "w", encoding="utf-8") as f:
            f.write("name,email,seats\nDana,dana@example.com,two\n")
        probe("F5", "load() of a CSV with seats 'two'", lambda: storage.load(path))
        probe("F5b", "CLI --list on that CSV", lambda: cli(["--list"], d)[1][-120:])

    with tempfile.TemporaryDirectory() as d:
        with open(os.path.join(d, "registrations.csv"), "w", encoding="utf-8") as f:
            f.write("name,email,seats\n")
        probe("F6", "CLI --list on a header-only CSV (no registrations)",
              lambda: cli(["--list"], d)[1])

    with tempfile.TemporaryDirectory() as d:
        probe("F9", "name with ANSI escape is stored and printed raw",
              lambda: (cli(["\x1b[31mRED\x1b[0m", "ansi@example.com", "1"], d)[0],
                       "\x1b" in cli(["--list"], d)[1]))

    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        e = event()
        register(e, "Dana   Serikova", "dana@example.com", 1)
    probe("F11", "Python stores inner spaces of the name unchanged",
          lambda: repr(e.registrations[-1]["name"]))


if __name__ == "__main__":
    main()
