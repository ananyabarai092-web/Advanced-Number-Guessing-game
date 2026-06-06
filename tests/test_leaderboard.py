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
    entry = Entry(name="Tester", score=123, attempts=3, time_seconds=5.5, datetime="now", difficulty="easy", won=True)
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
    entry = Entry(name="A", score=10, attempts=5, time_seconds=10.0, datetime="now", difficulty="medium", won=True)
    lb.add_entry(entry)
    s2 = lb.stats()
    assert s2["games_played"] == 1
    assert s2["highest_score"] >= 10


def test_leaderboard_winners_first(tmp_path):
    tmp_file = tmp_path / "lb3.json"
    lb.LB_FILE = tmp_file
    lb.init_file()
    lb.add_entry(Entry(name="WinnerFast", score=50, attempts=5, time_seconds=12.0, datetime="now", difficulty="easy", won=True))
    lb.add_entry(Entry(name="WinnerSlow", score=70, attempts=7, time_seconds=25.0, datetime="now", difficulty="easy", won=True))
    lb.add_entry(Entry(name="Loser", score=90, attempts=10, time_seconds=40.0, datetime="now", difficulty="easy", won=False))
    result = lb.top(3)
    assert result[0]["name"] == "WinnerFast"
    assert result[1]["name"] == "WinnerSlow"
    assert result[2]["name"] == "Loser"
