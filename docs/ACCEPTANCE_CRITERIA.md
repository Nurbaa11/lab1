# Acceptance criteria

These must stay true after every change. Each one is checked by an automated
test (`tests/test_acceptance.py`, added in Task 3) and by a manual scenario in
`scripts/repro_baseline.sh`.

| ID | Criterion | Baseline evidence |
|----|-----------|-------------------|
| AC1 | Adding a contact (name, surname, phone) from the console stores it, and it is still there after the user exits with `f`. | R0c: 3 rows before, 4 after |
| AC2 | "Show all" (`s`) lists every contact with ID, name, surname and phone. | R0: 3 rows printed |
| AC3 | Searching by name prefix returns exactly the contacts whose name starts with the prefix. | R1: `Ai` returns only Aigerim |
| AC4 | Deleting by exact phone number removes the contact with that phone and no other contact. | R13 shows unmatched input deletes nothing |
| AC5 | Pagination (`p`) returns at most *limit* rows ordered by ID, and non-numeric input prints a message instead of crashing. | R11 |

AC2 assumes a UTF-8 capable console. With the Windows default cp1251 encoding
and redirected output, `s` crashes (R0b). This is recorded as risk R-08.
