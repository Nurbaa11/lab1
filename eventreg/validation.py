"""Input validation: turns raw user input into clean values or an error message."""

NAME_MSG = "Name must be 2-50 characters"
EMAIL_MSG = "Invalid email address"
SEATS_MSG = "Seats must be a whole number from 1 to 4"


def clean_name(raw):
    name = str(raw).strip()
    if not 2 <= len(name) <= 50:
        raise ValueError(NAME_MSG)
    return name


def clean_email(raw):
    email = str(raw).strip().lower()
    if email.count("@") != 1 or " " in email:
        raise ValueError(EMAIL_MSG)
    local, domain = email.split("@")
    if not local or "." not in domain or domain[0] == "." or domain[-1] == ".":
        raise ValueError(EMAIL_MSG)
    return email


def clean_seats(raw, max_seats):
    try:
        seats = float(raw)
    except (TypeError, ValueError):
        raise ValueError(SEATS_MSG) from None
    if seats != int(seats) or not 1 <= seats <= max_seats:
        raise ValueError(SEATS_MSG)
    return int(seats)
