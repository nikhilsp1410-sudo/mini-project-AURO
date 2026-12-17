import pytest
from app.dsa.hash_maps import HashMaps


def test_hash_maps_basic_operations():
    hm = HashMaps()
    hm.put("rooms", "CR-101", {"capacity": 60, "type": "classroom"})
    hm.put("rooms", "Lab-201", {"capacity": 30, "type": "lab"})

    assert hm.get("rooms", "CR-101")["capacity"] == 60
    assert hm.get("rooms", "CR-101")["type"] == "classroom"
    assert hm.get("rooms", "NonExistent") is None

    # Overwrite
    hm.put("rooms", "CR-101", {"capacity": 70, "type": "classroom"})
    assert hm.get("rooms", "CR-101")["capacity"] == 70

    # Remove
    hm.remove("rooms", "CR-101")
    assert hm.get("rooms", "CR-101") is None


def test_hash_maps_inverted_indexes():
    hm = HashMaps()
    assignments = [
        {"assignment_id": "A1", "room": "CR-101", "faculty": "Dr. Smith", "batch": "CSE-A", "day": "Monday"},
        {"assignment_id": "A2", "room": "CR-102", "faculty": "Dr. Smith", "batch": "ECE-A", "day": "Tuesday"},
        {"assignment_id": "A3", "room": "CR-101", "faculty": "Dr. Davis", "batch": "MECH-A", "day": "Monday"},
    ]

    hm.build_indexes(assignments=assignments)

    # Inverted lookup by faculty
    assert hm.index_get("assignments_by_faculty", "Dr. Smith") == ["A1", "A2"]

    # Inverted lookup by room
    assert hm.index_get("assignments_by_room", "CR-101") == ["A1", "A3"]

    # Inverted lookup by day
    assert hm.index_get("assignments_by_day", "Monday") == ["A1", "A3"]
    assert hm.index_get("assignments_by_day", "Tuesday") == ["A2"]
