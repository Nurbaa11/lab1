"""Test-only Adapter: makes an in-memory sqlite3 connection look like psycopg2.

The repository speaks psycopg2's dialect (``%s`` placeholders, ``SERIAL``,
cursors usable as context managers). sqlite3 uses ``?``, has no ``SERIAL`` and
its cursors are not context managers. This adapter translates just those three
differences so the repository can be tested without a PostgreSQL server.

Known gap: sqlite ``LIKE`` is case-insensitive for ASCII while PostgreSQL's is
case-sensitive. Tests that depend on case run only against PostgreSQL.
"""

import sqlite3


def _translate(sql):
    return sql.replace("%s", "?").replace("SERIAL PRIMARY KEY",
                                          "INTEGER PRIMARY KEY AUTOINCREMENT")


class _Cursor:
    def __init__(self, cur):
        self._cur = cur

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self._cur.close()

    def execute(self, sql, params=None):
        self._cur.execute(_translate(sql), params or ())

    def fetchall(self):
        return self._cur.fetchall()


class SqliteAdapter:
    def __init__(self):
        self._conn = sqlite3.connect(":memory:")
        self.closed = False

    def cursor(self):
        return _Cursor(self._conn.cursor())

    def commit(self):
        self._conn.commit()

    def rollback(self):
        self._conn.rollback()

    def close(self):
        # Keep data readable after main() "closes" so tests can assert on it.
        self.closed = True
