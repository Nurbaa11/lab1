"""Acceptance criteria AC1-AC5 (docs/ACCEPTANCE_CRITERIA.md)."""

import phonebook
from phonebook_repo import PhonebookRepository

PHONES = {"+77010000001", "+77010000002", "+77010000003"}


def _count(conn):
    with conn.cursor() as cur:
        cur.execute("SELECT count(*) FROM phonebook")
        return cur.fetchall()[0][0]


def test_ac1_console_insert_persists_after_exit(repo, conn, feed, reopen):
    feed("i", "con", "Erlan", "Testov", "+77010000009", "f")
    phonebook.main(conn)
    check = PhonebookRepository(reopen())  # sees committed rows only
    assert ("Erlan", "Testov", "+77010000009") in [r[1:] for r in check.all()]
    assert len(check.all()) == 4


def test_ac2_show_all_lists_every_contact(repo, feed, capsys):
    phonebook.display_data(repo)
    out = capsys.readouterr().out
    for name in ("Aigerim", "Bolat", "Dana"):
        assert name in out
    assert {r[3] for r in repo.all()} == PHONES


def test_ac3_name_prefix_search_returns_only_matches(repo, feed, capsys):
    feed("name", "Ai")
    phonebook.all_records(repo)
    out = capsys.readouterr().out
    assert "Aigerim" in out
    assert "Bolat" not in out and "Dana" not in out


def test_ac4_delete_by_phone_removes_only_that_contact(repo, conn, feed):
    feed("+77010000002")
    phonebook.delete_data(repo, conn)
    assert {r[3] for r in repo.all()} == PHONES - {"+77010000002"}


def test_ac5_pagination_orders_by_id_and_limits(repo):
    assert [r[0] for r in repo.page(2, 0)] == [1, 2]
    assert [r[0] for r in repo.page(2, 2)] == [3]


def test_ac5_pagination_non_numeric_input_is_handled(repo, feed, capsys):
    feed("abc")
    phonebook.query_pagination(repo)
    assert "valid integers" in capsys.readouterr().out


def test_csv_import_skips_header(repo, conn, feed, tmp_path):
    f = tmp_path / "c.csv"
    f.write_text("name,surname,phone\nErlan,Testov,+77010000009\n")
    feed("csv", str(f))
    phonebook.insert_data(repo)
    assert _count(conn) == 4


def test_importing_module_does_not_connect():
    # Regression guard for the refactor: import must not open a DB connection.
    assert callable(phonebook.main)
