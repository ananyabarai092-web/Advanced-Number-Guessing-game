import random
from number_guessing import game as g


def test_generate_number_range():
    random.seed(1)
    n = g.generate_number()
    assert 1 <= n <= 100


def test_difficulty_attempts():
    assert g.difficulty_attempts('easy') == 10
    assert g.difficulty_attempts('medium') == 7
    assert g.difficulty_attempts('hard') == 5


def test_evaluate_hint_cases():
    assert g.evaluate_hint(50, 50) == 'correct'
    assert g.evaluate_hint(50, 49) == 'extremely_close'
    assert g.evaluate_hint(50, 46) == 'very_close'
    assert g.evaluate_hint(50, 60) == 'too_high'
    assert g.evaluate_hint(50, 40) == 'too_low'


def test_compute_score_type():
    score = g.compute_score('easy', 3, 5.0)
    assert isinstance(score, int)
    assert score >= 0
