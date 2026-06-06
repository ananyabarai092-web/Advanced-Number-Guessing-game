# Number Guessing Game

A professional, terminal-based Number Guessing Game built with Python. Features:

- Clean, modular code using functions and modules
- Three difficulties with different attempt counts
- Intelligent hints (Too High / Too Low / Very Close / Extremely Close)
- Score system (fewer attempts and faster times get higher scores)
- Persistent leaderboard stored locally in `data/leaderboard.json`
- Colored output with `colorama`
- Achievements and replay support
- Export leaderboard to CSV

Run the game:

```bash
python -m run
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Files:
- `number_guessing/game.py` — core game logic
- `number_guessing/leaderboard.py` — persistence and statistics
- `number_guessing/ui.py` — terminal UI and menu
- `run.py` — entry point
- `data/leaderboard.json` — leaderboard storage

This project is ready for showcasing on GitHub or LinkedIn as a small polished terminal game.
