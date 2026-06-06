import random
import time
from number_guessing import game as g
from number_guessing import leaderboard as lb

print('Smoke test start')
# determinism
random.seed(0)
# test generate
n = g.generate_number()
assert 1 <= n <= 100
print('generate_number OK:', n)
# test difficulty
assert g.difficulty_attempts('easy') == 10
assert g.difficulty_attempts('medium') == 7
assert g.difficulty_attempts('hard') == 5
print('difficulty_attempts OK')
# test evaluate_hint
assert g.evaluate_hint(50, 50) == 'correct'
assert g.evaluate_hint(50, 48) == 'extremely_close'
assert g.evaluate_hint(50, 46) == 'very_close'
assert g.evaluate_hint(50, 60) == 'too_high'
assert g.evaluate_hint(50, 40) == 'too_low'
print('evaluate_hint OK')
# test compute_score
s = g.compute_score('easy', 3, 5.0)
assert isinstance(s, int)
print('compute_score OK:', s)
# test leaderboard load/save
lb.init_file()
entries_before = lb.top(1)
print('leaderboard load OK, entries:', len(entries_before))
# exercise generator to completion (force loss by sending guesses unlikely to match)
random.seed(0)
gen = g.play_round('SmokeTester', 'easy')
next(gen)
last_state = None
for _ in range(20):
    try:
        state = gen.send(1)
        last_state = state
        if state.get('status') in ('won','lost'):
            break
    except StopIteration:
        break
print('play_round exercised, last state:', last_state)
print('Smoke test passed')
