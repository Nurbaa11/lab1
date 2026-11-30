"""CSV persistence for the registration list (so the CLI keeps state between runs)."""

import csv
import os

FIELDS = ["name", "email", "seats"]


def load(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return [{"name": r["name"], "email": r["email"], "seats": int(r["seats"])}
                for r in csv.DictReader(f)]


def save(path, registrations):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(registrations)
