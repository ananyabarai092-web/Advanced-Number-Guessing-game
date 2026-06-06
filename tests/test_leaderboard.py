import json
from pathlib import Path
from number_guessing import leaderboard as lb
from number_guessing.leaderboard import Entry


def test_leaderboard_add_and_top(tmp_path):
    # redirect LB_FILE to a temp file
    tmp_file = tmp_path / "lb.json"
    lb.LB_FILE = tmp_file
    # ensure init
    lb.init_file()
    entry = Entry(name="Tester", score=123, attempts=3, time_seconds=5.5, datetime="now", difficulty="easy")
    lb.add_entry(entry)
    top = lb.top(1)
    assert len(top) == 1
    assert top[0]["name"] == "Tester"


def test_stats_empty_and_nonempty(tmp_path):
    tmp_file = tmp_path / "lb2.json"
    lb.LB_FILE = tmp_file
    lb.init_file()
    s = lb.stats()
    assert s["games_played"] == 0
    # add entry
    entry = Entry(name="A", score=10, attempts=5, time_seconds=10.0, datetime="now", difficulty="medium")
    lb.add_entry(entry)
    s2 = lb.stats()
    assert s2["games_played"] == 1
    assert s2["highest_score"] >= 10
