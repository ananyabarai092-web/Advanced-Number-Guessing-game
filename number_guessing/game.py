"""Core game logic for Number Guessing Game.

Functions are small and testable: `play_round` implements a single playable round.
"""
import random
import time
from typing import Tuple


def generate_number(low: int = 1, high: int = 100) -> int:
    return random.randint(low, high)


def difficulty_attempts(level: str) -> int:
    levels = {"easy": 10, "medium": 7, "hard": 5}
    return levels.get(level.lower(), 7)


def evaluate_hint(secret: int, guess: int) -> str:
    diff = abs(secret - guess)
    if guess == secret:
        return "correct"
    if diff <= 2:
        return "extremely_close"
    if diff <= 5:
        return "very_close"
    if guess > secret:
        return "too_high"
    return "too_low"


def compute_score(difficulty: str, attempts_used: int, time_taken: float) -> int:
    base = 100
    # fewer attempts -> higher score
    penalty = (attempts_used - 1) * 8
    difficulty_multiplier = {"easy": 1.0, "medium": 1.2, "hard": 1.5}
    mult = difficulty_multiplier.get(difficulty.lower(), 1.0)
    time_bonus = 0
    if time_taken < 10:
        time_bonus = 25
    elif time_taken < 30:
        time_bonus = 15
    elif time_taken < 60:
        time_bonus = 5
    score = int(max(0, (base - penalty) * mult + time_bonus))
    return score


def play_round(player_name: str, difficulty: str) -> dict:
    secret = generate_number()
    attempts_allowed = difficulty_attempts(difficulty)
    attempts_used = 0
    start = time.time()
    result = {
        "player": player_name,
        "secret": secret,
        "attempts_allowed": attempts_allowed,
        "attempts_used": 0,
        "time_taken": 0.0,
        "won": False,
        "score": 0,
    }

    while attempts_used < attempts_allowed:
        attempts_used += 1
        # yield control to UI for input; UI handles validation and passes guesses back
        guess = yield {
            "attempts_left": attempts_allowed - attempts_used,
            "attempts_used": attempts_used,
            "status": "continue",
        }
        try:
            guess = int(guess)
        except (TypeError, ValueError):
            # go back to UI to request again without consuming extra attempt
            attempts_used -= 1
            yield {"error": "invalid_input", "attempts_left": attempts_allowed - attempts_used}
            continue

        hint = evaluate_hint(secret, guess)
        if hint == "correct":
            end = time.time()
            result["attempts_used"] = attempts_used
            result["time_taken"] = round(end - start, 2)
            result["won"] = True
            result["score"] = compute_score(difficulty, attempts_used, result["time_taken"])
            yield {"status": "won", "attempts_used": attempts_used, "time_taken": result["time_taken"], "score": result["score"], "secret": secret}
            return result
        else:
            yield {"status": "hint", "hint": hint, "attempts_left": attempts_allowed - attempts_used}

    # out of attempts
    end = time.time()
    result["attempts_used"] = attempts_used
    result["time_taken"] = round(end - start, 2)
    result["won"] = False
    result["score"] = compute_score(difficulty, attempts_used, result["time_taken"])
    yield {"status": "lost", "secret": secret, "attempts_used": attempts_used, "time_taken": result["time_taken"], "score": result["score"]}
    return result
