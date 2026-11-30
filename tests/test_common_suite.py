"""Runs the shared cases.json against the Python implementation."""

import copy
import json
import pathlib

import pytest

from eventreg.core import Event, register

DATA = json.loads((pathlib.Path(__file__).parent / "cases.json").read_text("utf-8"))


@pytest.mark.parametrize("case", DATA["cases"], ids=[c["id"] for c in DATA["cases"]])
def test_case(case):
    s = DATA["settings"]
    event = Event(s["capacity"], s["max_seats"], copy.deepcopy(DATA["initial"]))
    for step in case["steps"]:
        d = register(event, step["name"], step["email"], step["seats"])
        assert [d.status, d.message, d.seats_left] == step["expect"]
