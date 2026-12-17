import pytest
from app.dsa.optimizer import Optimizer


def test_optimizer_scoring_weights():
    opt = Optimizer()
    original = {
        "room": "CR-101",
        "day": "Monday",
        "time": "09:00 - 10:00",
        "building": "CS-Block"
    }

    # Case 0: No change
    same = dict(original)
    assert opt.score_assignment(same, original) == 0.0

    # Case 1: Room change only -> +1.0
    diff_room = dict(original, room="CR-102")
    assert opt.score_assignment(diff_room, original) == 1.0

    # Case 2: Time change on same day -> +2.0
    diff_time = dict(original, time="11:00 - 12:00")
    assert opt.score_assignment(diff_time, original) == 2.0

    # Case 3: Day change -> +5.0
    diff_day = dict(original, day="Tuesday")
    assert opt.score_assignment(diff_day, original) == 5.0

    # Case 4: Building change -> +4.0
    diff_bld = dict(original, building="Mech-Block")
    assert opt.score_assignment(diff_bld, original) == 4.0


def test_rank_alternatives_t10():
    """T10: Two feasible alternatives have different disruption -> Lower-disruption ranks higher."""
    opt = Optimizer()
    orig_assignments = {
        "A1": {"room": "CR-101", "day": "Monday", "time": "09:00 - 10:00"}
    }

    # Alt 1: Only change room (score 1.0)
    alt1 = {
        "A1": {"room": "CR-102", "day": "Monday", "time": "09:00 - 10:00"}
    }
    # Alt 2: Change day and time (score 5.0)
    alt2 = {
        "A1": {"room": "CR-101", "day": "Wednesday", "time": "14:00 - 15:00"}
    }

    ranked = opt.rank_alternatives([alt2, alt1], orig_assignments)

    assert len(ranked) == 2
    assert ranked[0]["disruption_score"] == 1.0
    assert ranked[0]["plan"] == alt1
    assert ranked[1]["disruption_score"] == 5.0
    assert ranked[1]["plan"] == alt2
