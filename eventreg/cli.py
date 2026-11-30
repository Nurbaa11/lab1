"""User-facing output: a small command-line front end.

Usage:
    python -m eventreg.cli NAME EMAIL SEATS [--data registrations.csv]
    python -m eventreg.cli --list [--data registrations.csv]
"""

import argparse
import sys

from eventreg import storage
from eventreg.core import Event, register

CAPACITY = 10
MAX_SEATS = 4
SAMPLE = [
    {"name": "Aigerim Sadykova", "email": "aigerim@example.com", "seats": 3},
    {"name": "Bolat Nurlanov", "email": "bolat@example.com", "seats": 2},
]


def main(argv=None):
    p = argparse.ArgumentParser(description="Python Workshop registration check")
    p.add_argument("name", nargs="?")
    p.add_argument("email", nargs="?")
    p.add_argument("seats", nargs="?")
    p.add_argument("--data", default="registrations.csv")
    p.add_argument("--list", action="store_true")
    args = p.parse_args(argv)

    regs = storage.load(args.data) or list(SAMPLE)
    event = Event(CAPACITY, MAX_SEATS, regs)

    if args.list:
        for r in event.registrations:
            print(f"{r['name']:<30} {r['email']:<30} {r['seats']}")
        print(f"Seats left: {event.seats_left()}")
        return 0

    d = register(event, args.name, args.email, args.seats)
    print(f"{d.status}: {d.message} (seats left: {d.seats_left})")
    if d.status == "ACCEPTED":
        storage.save(args.data, event.registrations)
    return 0 if d.status == "ACCEPTED" else 1


if __name__ == "__main__":
    sys.exit(main())
