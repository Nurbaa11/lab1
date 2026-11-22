import os

import pytest

from phonebook_repo import PhonebookRepository
from tests.sqlite_adapter import SqliteAdapter

SEED = [
    ("Aigerim", "Sadykova", "+77010000001"),
    ("Bolat", "Nurlanov", "+77010000002"),
    ("Dana", "Serikova", "+77010000003"),
]

# Optional: run every test against a real throwaway PostgreSQL as well, e.g.
#   PB_TEST_DSN="host=localhost port=5432 dbname=pp2_test user=postgres password=..."
PG_DSN = os.environ.get("PB_TEST_DSN")
BACKENDS = ["sqlite"] + (["postgres"] if PG_DSN else [])


def _postgres_conn():
    import psycopg2

    conn = psycopg2.connect(PG_DSN)
    with conn.cursor() as cur:
        cur.execute("DROP TABLE IF EXISTS phonebook")
    conn.commit()
    return conn


@pytest.fixture(params=BACKENDS)
def conn(request):
    c = SqliteAdapter() if request.param == "sqlite" else _postgres_conn()
    yield c
    if request.param == "postgres" and not c.closed:
        c.rollback()
        c.close()


@pytest.fixture
def reopen(request, conn):
    """Return a fresh connection that only sees committed data."""
    opened = []

    def _reopen():
        if isinstance(conn, SqliteAdapter):
            conn.rollback()
            return conn
        import psycopg2

        opened.append(psycopg2.connect(PG_DSN))
        return opened[-1]

    yield _reopen
    for c in opened:
        c.close()


@pytest.fixture
def repo(conn):
    r = PhonebookRepository(conn)
    r.create_table()
    for row in SEED:
        r.add(*row)
    conn.commit()
    return r


@pytest.fixture
def feed(monkeypatch):
    """Replace input() with a scripted list of answers."""

    def _feed(*answers):
        it = iter(answers)
        monkeypatch.setattr("builtins.input", lambda *_: next(it))

    return _feed
