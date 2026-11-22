"""Mitigation M2 for risks R-03 and R-04: search by surname/phone crashed."""

import phonebook


def test_r03_surname_prefix_search_works(repo, feed, capsys):
    feed("surname", "Sad")
    phonebook.all_records(repo)
    out = capsys.readouterr().out
    assert "Aigerim" in out
    assert "Bolat" not in out and "Dana" not in out


def test_r04_phone_prefix_search_works(repo, feed, capsys):
    feed("phone", "+77010000002")
    phonebook.all_records(repo)
    out = capsys.readouterr().out
    assert "Bolat" in out and "Aigerim" not in out


def test_r04_phone_prefix_matches_many(repo):
    assert len(repo.search_phone_prefix("+7701")) == 3


def test_r07_insert_survives_a_later_search(repo, conn, feed, reopen):
    # Baseline R7: a crash in search rolled back an uncommitted insert.
    feed("i", "con", "Erlan", "Testov", "+77010000009",
         "8", "phone", "1", "f")
    phonebook.main(conn)
    from phonebook_repo import PhonebookRepository
    assert len(PhonebookRepository(reopen()).all()) == 4
