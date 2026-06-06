"""Leaderboard persistence and statistics using a local JSON file."""
import json
from dataclasses import dataclass, asdict
from datetime import datetime
from typing import List
from statistics import mean
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
LB_FILE = DATA_DIR / "leaderboard.json"


@dataclass
class Entry:
    name: str
    score: int
    attempts: int
    time_seconds: float
    datetime: str
    difficulty: str
    won: bool


def _load() -> List[dict]:
    if not LB_FILE.exists():
        return []
    try:
        with LB_FILE.open("r", encoding="utf-8") as f:
            entries = json.load(f)
        if isinstance(entries, list):
            for entry in entries:
                if isinstance(entry, dict) and "won" not in entry:
                    entry["won"] = False
        return entries
    except Exception:
        return []


def _save(entries: List[dict]):
    with LB_FILE.open("w", encoding="utf-8") as f:
        json.dump(entries, f, indent=2)


def _leaderboard_sort_key(entry: dict):
    # Winners first, then faster completion times, then higher score.
    won = entry.get("won", False)
    time_seconds = entry.get("time_seconds", float("inf"))
    score = entry.get("score", 0)
    return (not won, time_seconds, -score)


def add_entry(entry: Entry):
    entries = _load()
    entries.append(asdict(entry))
    # Keep best results: winners first, then faster times, then higher score.
    entries = sorted(entries, key=_leaderboard_sort_key)[:1000]
    _save(entries)


def top(n: int = 10) -> List[dict]:
    entries = _load()
    entries = sorted(entries, key=_leaderboard_sort_key)
    return entries[:n]


def stats() -> dict:
    entries = _load()
    if not entries:
        return {"highest_score": 0, "average_score": 0.0, "games_played": 0, "win_rate": 0.0}
    scores = [e.get("score", 0) for e in entries]
    highest = max(scores)
    average = mean(scores)
    games_played = len(entries)
    wins = sum(1 for e in entries if e.get("won", False))
    win_rate = wins / games_played * 100 if games_played else 0.0
    return {
        "highest_score": highest,
        "average_score": round(average, 2),
        "games_played": games_played,
        "win_rate": round(win_rate, 2),
    }


def player_history(name: str) -> List[dict]:
    entries = _load()
    return [e for e in entries if e.get("name", "").lower() == name.lower()]


def export_csv(path: Path):
    entries = _load()
    import csv

    with open(path, "w", newline='', encoding='utf-8') as csvfile:
        fieldnames = ["name", "score", "attempts", "time_seconds", "datetime", "difficulty", "won"]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        for e in entries:
            writer.writerow({k: e.get(k, "") for k in fieldnames})


def init_file():
    if not LB_FILE.exists():
        _save([])


# Initialize on import
init_file()
