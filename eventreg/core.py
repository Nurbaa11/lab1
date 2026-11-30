"""Core logic: decide on a registration request against the current state."""

from dataclasses import dataclass, field

from eventreg.validation import clean_email, clean_name, clean_seats

DUPLICATE_MSG = "This email is already registered"


@dataclass
class Event:
    capacity: int
    max_seats: int
    registrations: list = field(default_factory=list)  # dicts: name, email, seats

    def seats_left(self):
        return self.capacity - sum(r["seats"] for r in self.registrations)


@dataclass
class Decision:
    status: str
    message: str
    seats_left: int


def register(event, name, email, seats):
    """Validate one request; append it to event.registrations if accepted."""
    left = event.seats_left()
    try:
        name = clean_name(name)
        email = clean_email(email)
        seats = clean_seats(seats, event.max_seats)
    except ValueError as err:
        return Decision("REJECTED", str(err), left)

    if any(r["email"] == email for r in event.registrations):
        return Decision("REJECTED", DUPLICATE_MSG, left)
    if seats > left:
        return Decision("REJECTED", f"Not enough seats: {left} left", left)

    event.registrations.append({"name": name, "email": email, "seats": seats})
    return Decision("ACCEPTED", "Registered", left - seats)
