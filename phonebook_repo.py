"""Data access for the ``phonebook`` table.

This module never calls ``input()`` or ``print()``. It receives an open DB-API
connection (psycopg2 in production, an adapter in tests) and does not commit:
the caller decides when a transaction ends, exactly as the original script did.
"""

COLUMNS = ("user_id", "name", "surname", "phone")

CREATE_TABLE_SQL = """CREATE TABLE IF NOT EXISTS phonebook (
      user_id SERIAL PRIMARY KEY,
      name VARCHAR(255) NOT NULL,
      surname VARCHAR(255) NOT NULL,
      phone VARCHAR(255) NOT NULL
)
"""

INSERT_SQL = "INSERT INTO phonebook (name, surname, phone) VALUES (%s, %s, %s)"


class PhonebookRepository:
    """All SQL used by the phonebook, behind one small interface."""

    def __init__(self, conn):
        self.conn = conn

    def _fetch(self, sql, params=None):
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    def _execute(self, sql, params=None):
        with self.conn.cursor() as cur:
            cur.execute(sql, params)

    def create_table(self):
        self._execute(CREATE_TABLE_SQL)

    def add(self, name, surname, phone):
        self._execute(INSERT_SQL, (name, surname, phone))

    def add_rows(self, rows):
        for row in rows:
            self._execute(INSERT_SQL, tuple(row))

    def delete_by_phone(self, phone):
        self._execute("DELETE FROM phonebook WHERE phone = %s", (phone,))

    def all(self):
        return self._fetch("SELECT * from phonebook;")

    def page(self, limit, offset):
        return self._fetch(
            "SELECT * FROM phonebook ORDER BY user_id LIMIT %s OFFSET %s",
            (limit, offset),
        )

    def find_by_column(self, column, value):
        # Column names cannot be bound as parameters, so they must come from a
        # fixed allowlist. Values are always bound with %s (risk R-02).
        if column not in COLUMNS:
            raise ValueError(f"unknown column: {column!r}")
        sql = f"SELECT * FROM phonebook WHERE {column} = %s"  # nosec B608
        return self._fetch(sql, (value,))

    def _search_prefix(self, column, prefix):
        # Values are bound with %s, never formatted into SQL (risk R-01).
        return self._fetch(
            f"SELECT * FROM phonebook WHERE {column} LIKE %s",  # nosec B608
            (prefix + "%",),
        )

    def search_name_prefix(self, name):
        return self._search_prefix("name", name)

    # The two methods below keep the original column choice, including the
    # baseline defects R-03/R-04 (fixed in the next mitigation commit).

    def search_surname_prefix(self, surname):
        return self._search_prefix("surname", surname)

    def search_number_prefix(self, number):
        return self._search_prefix("number", number)
