| Step | Kind | Input (name, email, seats) | Expected | Code observed | Low-code observed | Code / Low-code |
|---|---|---|---|---|---|---|
| TC01.1 | normal | `'Dana Serikova', 'dana@example.com', 2` | ACCEPTED / Registered / 3 | ACCEPTED / Registered / 3 | ACCEPTED / Registered / 3 | Pass / Pass |
| TC02.1 | boundary: max seats, exact fill | `'Erlan Testov', 'erlan@example.com', 4` | ACCEPTED / Registered / 1 | ACCEPTED / Registered / 1 | ACCEPTED / Registered / 1 | Pass / Pass |
| TC02.2 |  | `'Farida Omarova', 'farida@example.com', 1` | ACCEPTED / Registered / 0 | ACCEPTED / Registered / 0 | ACCEPTED / Registered / 0 | Pass / Pass |
| TC03.1 | boundary: seats 0 and 5 | `'Dana Serikova', 'dana@example.com', 0` | REJECTED / Seats must be a whole number from 1 to 4 / 5 | REJECTED / Seats must be a whole number from 1 to 4 / 5 | REJECTED / Seats must be a whole number from 1 to 4 / 5 | Pass / Pass |
| TC03.2 |  | `'Dana Serikova', 'dana@example.com', 5` | REJECTED / Seats must be a whole number from 1 to 4 / 5 | REJECTED / Seats must be a whole number from 1 to 4 / 5 | REJECTED / Seats must be a whole number from 1 to 4 / 5 | Pass / Pass |
| TC04.1 | invalid input: non-numeric and decimal seats | `'Dana Serikova', 'dana@example.com', 'abc'` | REJECTED / Seats must be a whole number from 1 to 4 / 5 | REJECTED / Seats must be a whole number from 1 to 4 / 5 | REJECTED / Seats must be a whole number from 1 to 4 / 5 | Pass / Pass |
| TC04.2 |  | `'Dana Serikova', 'dana@example.com', 2.5` | REJECTED / Seats must be a whole number from 1 to 4 / 5 | REJECTED / Seats must be a whole number from 1 to 4 / 5 | REJECTED / Seats must be a whole number from 1 to 4 / 5 | Pass / Pass |
| TC05.1 | invalid input: email | `'Dana Serikova', 'dana.example.com', 2` | REJECTED / Invalid email address / 5 | REJECTED / Invalid email address / 5 | REJECTED / Invalid email address / 5 | Pass / Pass |
| TC05.2 |  | `'Dana Serikova', 'dana@example', 2` | REJECTED / Invalid email address / 5 | REJECTED / Invalid email address / 5 | REJECTED / Invalid email address / 5 | Pass / Pass |
| TC05.3 |  | `'Dana Serikova', 'da na@example.com', 2` | REJECTED / Invalid email address / 5 | REJECTED / Invalid email address / 5 | REJECTED / Invalid email address / 5 | Pass / Pass |
| TC06.1 | invalid input: name, and error priority | `'   ', 'x@example.com', 1` | REJECTED / Name must be 2-50 characters / 5 | REJECTED / Name must be 2-50 characters / 5 | REJECTED / Name must be 2-50 characters / 5 | Pass / Pass |
| TC06.2 |  | `'D', 'bad-email', 9` | REJECTED / Name must be 2-50 characters / 5 | REJECTED / Name must be 2-50 characters / 5 | REJECTED / Name must be 2-50 characters / 5 | Pass / Pass |
| TC07.1 | repeated operation: duplicate, case and spaces | `'Dana Serikova', 'dana@example.com', 1` | ACCEPTED / Registered / 4 | ACCEPTED / Registered / 4 | ACCEPTED / Registered / 4 | Pass / Pass |
| TC07.2 |  | `'Dana Serikova', 'dana@example.com', 1` | REJECTED / This email is already registered / 4 | REJECTED / This email is already registered / 4 | REJECTED / This email is already registered / 4 | Pass / Pass |
| TC07.3 |  | `'Aigerim S.', '  AIGERIM@Example.COM ', 1` | REJECTED / This email is already registered / 4 | REJECTED / This email is already registered / 4 | REJECTED / This email is already registered / 4 | Pass / Pass |
| TC08.1 | error feedback: capacity, then recovery | `'Dana Serikova', 'dana@example.com', 4` | ACCEPTED / Registered / 1 | ACCEPTED / Registered / 1 | ACCEPTED / Registered / 1 | Pass / Pass |
| TC08.2 |  | `'Erlan Testov', 'erlan@example.com', 2` | REJECTED / Not enough seats: 1 left / 1 | REJECTED / Not enough seats: 1 left / 1 | REJECTED / Not enough seats: 1 left / 1 | Pass / Pass |
| TC08.3 |  | `'Erlan Testov', 'erlan@example.com', 1` | ACCEPTED / Registered / 0 | ACCEPTED / Registered / 0 | ACCEPTED / Registered / 0 | Pass / Pass |
| TC09.1 | boundary: name length 2 and 51 | `'Al', 'al@example.com', 1` | ACCEPTED / Registered / 4 | ACCEPTED / Registered / 4 | ACCEPTED / Registered / 4 | Pass / Pass |
| TC09.2 |  | `'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA', 'long@example.com', 1` | REJECTED / Name must be 2-50 characters / 4 | REJECTED / Name must be 2-50 characters / 4 | REJECTED / Name must be 2-50 characters / 4 | Pass / Pass |
| TC10.1 | invalid input: empty seats; digits typed as text | `'Dana Serikova', 'dana@example.com', ''` | REJECTED / Seats must be a whole number from 1 to 4 / 5 | REJECTED / Seats must be a whole number from 1 to 4 / 5 | REJECTED / Seats must be a whole number from 1 to 4 / 5 | Pass / Pass |
| TC10.2 |  | `'Dana Serikova', 'dana@example.com', '3'` | ACCEPTED / Registered / 2 | ACCEPTED / Registered / 2 | ACCEPTED / Registered / 2 | Pass / Pass |

Cases passed: code 10/10, low-code 10/10. Steps: 22.
