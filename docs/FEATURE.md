# Feature contract: event registration check

## User, problem, feature and scope

**User.** A student club organiser who runs small free events, such as a
weekend Python workshop, and the students who sign up for them.

**Problem.** Sign-ups currently arrive through a chat. The organiser checks
each message by hand. People register twice, ask for more seats than are
left, or send unusable contact details. The organiser often finds out only
on the day that the room is overbooked.

**Feature.** One operation: *register a request for an event*. A request has
a name, an email address and a number of seats. The feature validates the
request against fixed rules, checks it against the registrations already
accepted, and returns one decision: ACCEPTED or REJECTED. It also returns
one clear message and the number of seats left. An accepted request is added
to the registration list, so the next request sees the updated state.

**Scope.** In scope: the validation rules, the duplicate and capacity
checks, the decision, the message, and the updated seat count. Out of
scope: payments, login, email sending, cancellations, editing
registrations, several events at once and any real personal data. Only
invented sample data is used. The same feature is built twice: once in
Python code and once in Microsoft Excel formulas (low-code). Both use
identical inputs, rules, outputs and sample data so the two can be
compared with one shared test suite.

## Inputs

| Input | Type | Example |
|-------|------|---------|
| `name` | text | `Dana Serikova` |
| `email` | text | `dana@example.com` |
| `seats` | number or text typed by the user | `2` |
| state: registrations | list of accepted (name, email, seats) | see sample data |
| settings: capacity | integer | `10` |
| settings: max seats per request | integer | `4` |

## Rules (checked in this order; the first failing rule decides the message)

| # | Rule | Message when it fails |
|---|------|-----------------------|
| R1 | Name, after trimming spaces, has 2 to 50 characters. | `Name must be 2-50 characters` |
| R2 | Email, after trimming and lower-casing: exactly one `@`; at least one character before it; the part after it contains a `.` that is neither its first nor its last character; no spaces. | `Invalid email address` |
| R3 | Seats is a whole number from 1 to 4. Text such as `abc`, an empty value, or `2.5` fails. Digits typed as text, such as `"3"`, count as the number. | `Seats must be a whole number from 1 to 4` |
| R4 | The normalised email is not already in the registration list (case-insensitive). | `This email is already registered` |
| R5 | Seats requested is not more than the seats left (capacity minus all accepted seats). | `Not enough seats: N left` |

## Outputs

| Output | Values |
|--------|--------|
| status | `ACCEPTED` or `REJECTED` |
| message | `Registered` when accepted, otherwise the message of the first failing rule |
| seats_left | seats left **after** the request (unchanged when rejected) |

When accepted, the request is appended to the registration list with the
trimmed name, the normalised email and the seat count.

## Sample data (initial state for every test case)

Event "Python Workshop", capacity 10, max 4 seats per request.

| Name | Email | Seats |
|------|-------|-------|
| Aigerim Sadykova | aigerim@example.com | 3 |
| Bolat Nurlanov | bolat@example.com | 2 |

Seats left at the start: 5.

## Acceptance criteria

| ID | Criterion (observable) |
|----|------------------------|
| AC1 | A valid request within capacity returns ACCEPTED, `Registered`, and seats left reduced by the seats requested. |
| AC2 | Invalid name, email or seats (including empty, whitespace-only, 0, 5, decimal and non-numeric input) returns REJECTED with the rule's message, and the state does not change. |
| AC3 | A second request with an email already registered, in any letter case or with surrounding spaces, returns REJECTED `This email is already registered`. |
| AC4 | A request for more seats than are left returns REJECTED `Not enough seats: N left` with the correct N; a request for exactly the seats left is ACCEPTED and leaves 0. |
| AC5 | After a rejection the feature keeps working: the next valid request is processed normally (no crash, no broken state). |
| AC6 | Every decision shows exactly one message from the table above; no raw error, traceback or spreadsheet error value (`#VALUE!` etc.) reaches the user. |
