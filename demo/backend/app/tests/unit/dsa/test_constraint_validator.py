import pytest
from app.dsa.constraint_validator import ConstraintValidator


def test_capacity_constraint_t4():
    """T4: Room capacity is too small -> Candidate rejected"""
    rooms = [{"room_id": "R1", "capacity": 40, "type": "classroom"}]
    validator = ConstraintValidator(rooms=rooms)

    invalid_assignment = {
        "assignment_id": "A1",
        "room": "R1",
        "required_capacity": 60,
        "day": "Monday",
        "time": "09:00 - 10:00"
    }

    err = validator.validate_assignment(invalid_assignment, [])
    assert err is not None
    assert "Capacity violation" in err


def test_room_type_constraint_t5():
    """T5: Lab activity requires laboratory room -> Candidate rejected if lecture hall"""
    rooms = [{"room_id": "LH-1", "capacity": 100, "type": "classroom"}]
    validator = ConstraintValidator(rooms=rooms)

    lab_assignment = {
        "assignment_id": "Lab1",
        "room": "LH-1",
        "type": "lab",
        "day": "Monday",
        "time": "14:00 - 16:00"
    }

    err = validator.validate_assignment(lab_assignment, [])
    assert err is not None
    assert "Room type mismatch" in err


def test_double_booking_prevention():
    validator = ConstraintValidator()
    existing = [{
        "assignment_id": "E1",
        "room": "CR-101",
        "day": "Friday",
        "time": "10:00 - 11:00",
        "faculty": "Prof. Rao",
        "batch": "ECE-A"
    }]

    new_candidate = {
        "assignment_id": "N1",
        "room": "CR-101",
        "day": "Friday",
        "time": "10:30 - 11:30",
        "faculty": "Prof. Kumar",
        "batch": "ECE-B"
    }

    err = validator.validate_assignment(new_candidate, existing)
    assert err is not None
    assert "Room conflict" in err
