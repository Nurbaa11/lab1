"""Regression tests for the confirmed review findings that were fixed."""

import pytest

from eventreg import cli, storage
from eventreg.core import Event, register
from eventreg.validation import SEATS_MSG


def fresh():
    return Event(10, 4, [{"name": "Aigerim Sadykova", "email": "aigerim@example.com",
                          "seats": 3}])


@pytest.mark.parametrize("bad", ["nan", "inf", "-inf", float("nan"), float("inf"),
                                 True, False, "1e0", " ", None, "4.0"])
def test_f1_f2_f8_seats_rejected_with_rule_message(bad):
    d = register(fresh(), "Dana Serikova", "dana@example.com", bad)
    assert (d.status, d.message) == ("REJECTED", SEATS_MSG)


@pytest.mark.parametrize("ok, expected", [(2, 2), (2.0, 2), ("2", 2), (" 3 ", 3)])
def test_f1_valid_seat_forms_still_accepted(ok, expected):
    e = fresh()
    assert register(e, "Dana Serikova", "dana@example.com", ok).status == "ACCEPTED"
    assert e.registrations[-1]["seats"] == expected


def test_f3_missing_name_is_rejected_not_stored_as_None():
    e = fresh()
    d = register(e, None, "x@example.com", 1)
    assert d.message == "Name must be 2-50 characters"
    assert len(e.registrations) == 1


def test_f3_cli_requires_all_arguments(tmp_path, capsys):
    with pytest.raises(SystemExit) as exc:
        cli.main(["--data", str(tmp_path / "r.csv")])
    assert exc.value.code == 2
    assert "required" in capsys.readouterr().err


@pytest.mark.parametrize("name", ['=HYPERLINK("http://example.invalid","x")',
                                  "+1+1", "-2+3", "@SUM(1)"])
def test_f4_formula_like_names_are_neutralised_in_csv_and_round_trip(tmp_path, name):
    path = tmp_path / "r.csv"
    storage.save(path, [{"name": name, "email": "eve@example.com", "seats": 1}])
    cell = path.read_text("utf-8").splitlines()[1]
    assert not cell.lstrip('"').startswith(("=", "+", "-", "@"))
    assert storage.load(path)[0]["name"] == name


def test_f5_corrupt_csv_gives_clear_error_and_no_change(tmp_path, capsys):
    path = tmp_path / "r.csv"
    path.write_text("name,email,seats\nDana,dana@example.com,two\n", "utf-8")
    args = ["Erlan Testov", "erlan@example.com", "1", "--data", str(path)]
    assert cli.main(args) == 2
    assert "damaged" in capsys.readouterr().out
    assert "two" in path.read_text("utf-8")


def test_header_only_csv_means_empty_list_not_sample(tmp_path, capsys):
    path = tmp_path / "r.csv"
    path.write_text("name,email,seats\n", "utf-8")
    cli.main(["--list", "--data", str(path)])
    assert "Seats left: 10" in capsys.readouterr().out
