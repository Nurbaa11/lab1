"""Mitigation M1 for risks R-01 and R-02: SQL injection."""

import phonebook


def test_r01_injection_in_name_search_matches_nothing(repo, capsys, feed):
    feed("name", "zzz' OR 1=1 --")
    phonebook.all_records(repo)
    assert capsys.readouterr().out == ""


def test_r01_injection_cannot_delete_rows(repo, conn, feed):
    feed("name", "x'; DELETE FROM phonebook; SELECT 1 --")
    phonebook.all_records(repo)
    conn.commit()
    assert len(repo.all()) == 3


def test_r01_quote_in_name_is_treated_as_data(repo, conn):
    repo.add("O'Brien", "Testov", "+77010000009")
    assert [r[1] for r in repo.search_name_prefix("O'B")] == ["O'Brien"]


def test_r02_unknown_column_is_rejected(repo, feed, capsys):
    feed("1=1 OR name", "nobody")
    phonebook.query_data(repo)
    out = capsys.readouterr().out
    assert "Unknown column" in out
    assert "Aigerim" not in out


def test_r02_allowed_column_still_works(repo, feed, capsys):
    feed("phone", "+77010000002")
    phonebook.query_data(repo)
    out = capsys.readouterr().out
    assert "Bolat" in out and "Aigerim" not in out
