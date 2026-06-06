"""Terminal UI for the Number Guessing Game.

Handles menus, input validation, colors, and presentation. Uses `game` and `leaderboard` modules.
"""
import sys
import time
from datetime import datetime
from typing import Optional

from colorama import Fore, Style, init

from .game import play_round
from .leaderboard import Entry, add_entry, top, stats, player_history, export_csv

init(autoreset=True)


def clear():
    print("\n" * 2)


def welcome_screen():
    clear()
    print(Fore.CYAN + "╔════════════════════════════════════════════════╗")
    print(Fore.CYAN + "║" + Style.BRIGHT + "      Welcome to the Number Guessing Game!      " + Fore.CYAN + "║")
    print(Fore.CYAN + "╠════════════════════════════════════════════════╝")
    print("Guess the secret number between 1 and 100.")
    print("Choose a difficulty: Easy (10 attempts), Medium (7), Hard (5).")
    print("Hints: Too High / Too Low / Very Close / Extremely Close")
    print("Earn higher scores for fewer attempts and faster completion! 🎯\n")


def prompt_name() -> str:
    while True:
        name = input(Fore.YELLOW + "Enter your name: ").strip()
        if name:
            return name
        print(Fore.RED + "Name cannot be empty.")


def prompt_menu() -> str:
    print(Fore.GREEN + "
Main Menu:")
    print("1) Start Game")
    print("2) View Leaderboard")
    print("3) View Statistics")
    print("4) Export Leaderboard to CSV")
    print("5) Exit")
    choice = input(Fore.YELLOW + "Select an option (1-5): ")
    return choice.strip()


def choose_difficulty() -> str:
    while True:
        d = input(Fore.YELLOW + "Choose difficulty - Easy/Medium/Hard [Easy]: ").strip() or "Easy"
        if d.lower() in ("easy", "medium", "hard"):
            return d.lower()
        print(Fore.RED + "Invalid difficulty. Try again.")


def format_hint(hint: str) -> str:
    if hint == "too_high":
        return Fore.MAGENTA + "Too High 🔻"
    if hint == "too_low":
        return Fore.MAGENTA + "Too Low 🔺"
    if hint == "very_close":
        return Fore.YELLOW + "Very Close 🔥"
    if hint == "extremely_close":
        return Fore.YELLOW + Style.BRIGHT + "Extremely Close 🔥🔥"
    return ""


def start_game_flow():
    name = prompt_name()
    difficulty = choose_difficulty()
    gen = play_round(name, difficulty)
    next(gen)  # start generator
    attempts_used = 0
    start_time = time.time()
    while True:
        state = gen.send(None)
        # handle prompts from generator
        if state.get("error") == "invalid_input":
            print(Fore.RED + "Please enter a valid integer.")
            continue
        if state["status"] == "continue":
            print(Fore.CYAN + f"Attempts left: {state['attempts_left']}")
            guess = input(Fore.YELLOW + "Your guess: ")
            try:
                gen.send(int(guess))
            except ValueError:
                print(Fore.RED + "Invalid input — enter a number.")
                # send back None to let generator yield invalid_input handling
                gen.send(None)
        elif state["status"] == "hint":
            print(format_hint(state["hint"]))
            print(Fore.CYAN + f"Attempts left: {state['attempts_left']}")
            guess = input(Fore.YELLOW + "Your guess: ")
            try:
                gen.send(int(guess))
            except ValueError:
                print(Fore.RED + "Invalid input — enter a number.")
                gen.send(None)
        elif state["status"] == "won":
            end_time = time.time()
            time_taken = state["time_taken"]
            score = state["score"]
            attempts = state["attempts_used"]
            secret = state["secret"]
            print(Fore.GREEN + f"🎉 You won! The number was {secret}")
            print(Fore.CYAN + f"Attempts used: {attempts}")
            print(Fore.CYAN + f"Time taken: {time_taken}s")
            print(Fore.MAGENTA + f"Score: {score}")
            # achievements
            achievements = []
            history = player_history(name)
            if not any(h.get("score", 0) > 0 for h in history):
                achievements.append("First Win 🏅")
            if time_taken < 10:
                achievements.append("Fast Guesser ⚡")
            if attempts == 1:
                achievements.append("Perfect Guess 🎯")
            # save to leaderboard
            entry = Entry(name=name, score=score, attempts=attempts, time_seconds=time_taken, datetime=datetime.now().isoformat(), difficulty=difficulty)
            add_entry(entry)
            print(Fore.YELLOW + "Achievements: " + (", ".join(achievements) if achievements else "None"))
            if prompt_replay():
                return True
            return False
        elif state["status"] == "lost":
            secret = state["secret"]
            attempts = state["attempts_used"]
            time_taken = state["time_taken"]
            score = state["score"]
            print(Fore.RED + f"☠️  You lost. The correct number was {secret}")
            print(Fore.CYAN + f"Attempts used: {attempts}")
            print(Fore.CYAN + f"Time taken: {time_taken}s")
            print(Fore.MAGENTA + f"Score: {score}")
            entry = Entry(name=name, score=score, attempts=attempts, time_seconds=time_taken, datetime=datetime.now().isoformat(), difficulty=difficulty)
            add_entry(entry)
            if prompt_replay():
                return True
            return False


def view_leaderboard():
    rows = top(10)
    if not rows:
        print(Fore.CYAN + "No leaderboard data yet.")
        return
    print(Fore.GREEN + "\nTop 10 Leaderboard:\n")
    for i, r in enumerate(rows, 1):
        print(Fore.YELLOW + f"{i}. {r['name']} — Score: {r['score']} — Attempts: {r['attempts']} — Time: {r['time_seconds']}s — {r.get('datetime','')}")


def view_stats():
    s = stats()
    print(Fore.GREEN + "\nGame Statistics:")
    print(Fore.CYAN + f"Highest score: {s['highest_score']}")
    print(Fore.CYAN + f"Average score: {s['average_score']}")
    print(Fore.CYAN + f"Games played: {s['games_played']}")
    print(Fore.CYAN + f"Win rate: {s['win_rate']}%")


def prompt_replay() -> bool:
    ans = input(Fore.YELLOW + "Play again? (y/N): ")
    return ans.strip().lower() in ("y", "yes")


def export_leaderboard_prompt():
    path = input(Fore.YELLOW + "Export CSV path (default: leaderboard_export.csv): ") or "leaderboard_export.csv"
    try:
        export_csv(Path(path))
        print(Fore.GREEN + f"Exported to {path}")
    except Exception as e:
        print(Fore.RED + f"Export failed: {e}")


def main_menu():
    welcome_screen()
    while True:
        choice = prompt_menu()
        if choice == "1":
            replay = start_game_flow()
            if not replay:
                welcome_screen()
        elif choice == "2":
            view_leaderboard()
        elif choice == "3":
            view_stats()
        elif choice == "4":
            from pathlib import Path
            export_leaderboard_prompt()
        elif choice == "5":
            print(Fore.CYAN + "Thanks for playing — goodbye!")
            sys.exit(0)
        else:
            print(Fore.RED + "Invalid selection.")
