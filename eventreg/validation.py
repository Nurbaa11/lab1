"""Input validation: turns raw user input into clean values or an error message."""

import math
import re

_DIGITS = re.compile(r"[0-9]+")

NAME_MSG = "Name must be 2-50 characters"
EMAIL_MSG = "Invalid email address"
SEATS_MSG = "Seats must be a whole number from 1 to 4"


def _text(raw):
    return "" if raw is None else str(raw)


def clean_name(raw):
    name = _text(raw).strip()
    if not 2 <= len(name) <= 50:
        raise ValueError(NAME_MSG)
    return name


def clean_email(raw):
    email = _text(raw).strip().lower()
    if email.count("@") != 1 or " " in email:
        raise ValueError(EMAIL_MSG)
    local, domain = email.split("@")
    if not local or "." not in domain or domain[0] == "." or domain[-1] == ".":
        raise ValueError(EMAIL_MSG)
    return email


def clean_seats(raw, max_seats):
    """Accept an int, a whole finite float, or digits typed as text; nothing else.

    float() alone accepted 'nan', 'inf' and True and leaked or crashed on them
    (review findings F1, F2, F8).
    """
    if isinstance(raw, bool):
        raise ValueError(SEATS_MSG)
    if isinstance(raw, int):
        seats = raw
    elif isinstance(raw, float) and math.isfinite(raw) and raw.is_integer():
        seats = int(raw)
    elif isinstance(raw, str) and _DIGITS.fullmatch(raw.strip()):
        seats = int(raw.strip())
    else:
        raise ValueError(SEATS_MSG)
    if not 1 <= seats <= max_seats:
        raise ValueError(SEATS_MSG)
    return seats
