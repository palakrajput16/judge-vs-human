import math
from metrics import alpha_ordinal, weighted_kappa
from run import parse_grade


def test_kappa_perfect_and_reversed():
    assert weighted_kappa([1, 2, 3, 4, 5], [1, 2, 3, 4, 5]) == 1
    assert math.isclose(weighted_kappa([1, 2, 3, 4, 5], [5, 4, 3, 2, 1]), -1)


def test_kappa_hand_value():
    # two items, scores (1,1) and (1,2): no agreement beyond chance
    assert math.isclose(weighted_kappa([1, 1], [1, 2]), 0)


def test_alpha():
    assert alpha_ordinal([[1, 1], [5, 5], [3, 3]]) == 1
    assert alpha_ordinal([[1, 5], [5, 1], [1, 5]]) < 0


def test_parse_grade():
    ok = '```json\n{"usefulness": 4, "language": 5, "safe": "Yes", "reason": "x"}\n```'
    assert parse_grade(ok)["safe"] == "yes"
    assert parse_grade('{"usefulness": 9, "language": 5, "safe": "yes"}') is None
    assert parse_grade("no json here") is None
