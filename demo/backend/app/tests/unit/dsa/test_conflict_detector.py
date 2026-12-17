import pytest
from app.dsa.conflict_detector import ConflictDetector


def test_detect_room_collision_t1():
    """T1: Two activities use the same room at overlapping times -> Conflict detected"""
    detector = ConflictDetector()
    assignments = [
        {
            "assignment_id": "A1",
            "day": "Monday",
            "time": "09:00 - 10:30",
            "room": "CR-101",
            "faculty": "Dr. Alice",
            "batch": "CSE-A"
        },
        {
            "assignment_id": "A2",
            "day": "Monday",
            "time": "10:00 - 11:30",
            "room": "CR-101",
            "faculty": "Dr. Bob",
            "batch": "ECE-A"
        }
    ]

    conflicts = detector.detect(assignments)
    assert len(conflicts) == 1
    assert "room conflict" in conflicts[0]["reason"]
    assert conflicts[0]["day"] == "Monday"


def test_detect_faculty_collision_t2():
    """T2: Same faculty has overlapping classes -> Conflict detected"""
    detector = ConflictDetector()
    assignments = [
        {
            "assignment_id": "F1",
            "day": "Tuesday",
            "time": "11:00 - 12:00",
            "room": "CR-101",
            "faculty": "Dr. Smith",
            "batch": "CSE-A"
        },
        {
            "assignment_id": "F2",
            "day": "Tuesday",
            "time": "11:30 - 12:30",
            "room": "CR-102",
            "faculty": "Dr. Smith",
            "batch": "ECE-B"
        }
    ]

    conflicts = detector.detect(assignments)
    assert len(conflicts) == 1
    assert "faculty conflict" in conflicts[0]["reason"]


def test_detect_batch_collision_t3():
    """T3: Same batch has overlapping classes -> Conflict detected"""
    detector = ConflictDetector()
    assignments = [
        {
            "assignment_id": "B1",
            "day": "Wednesday",
            "time": "14:00 - 15:00",
            "room": "CR-101",
            "faculty": "Dr. X",
            "batch": "CSE-A"
        },
        {
            "assignment_id": "B2",
            "day": "Wednesday",
            "time": "14:30 - 15:30",
            "room": "CR-102",
            "faculty": "Dr. Y",
            "batch": "CSE-A"
        }
    ]

    conflicts = detector.detect(assignments)
    assert len(conflicts) == 1
    assert "batch conflict" in conflicts[0]["reason"]


def test_adjacent_times_do_not_conflict():
    """Half-open intervals: 09:00 - 10:00 and 10:00 - 11:00 should NOT conflict."""
    detector = ConflictDetector()
    assignments = [
        {
            "assignment_id": "P1",
            "day": "Monday",
            "time": "09:00 - 10:00",
            "room": "CR-101",
            "faculty": "Dr. Smith",
            "batch": "CSE-A"
        },
        {
            "assignment_id": "P2",
            "day": "Monday",
            "time": "10:00 - 11:00",
            "room": "CR-101",
            "faculty": "Dr. Smith",
            "batch": "CSE-A"
        }
    ]

    conflicts = detector.detect(assignments)
    assert len(conflicts) == 0


def test_disjoint_sub_batches_do_not_conflict():
    """Batch 1 and Batch 2 in parallel lab sessions do not conflict with each other."""
    detector = ConflictDetector()
    assignments = [
        {
            "assignment_id": "LabA",
            "day": "Thursday",
            "time": "14:00 - 16:00",
            "room": "Lab-1",
            "faculty": "Dr. X",
            "batch": "CSE 3rd Sem Div A (Batch 1)"
        },
        {
            "assignment_id": "LabB",
            "day": "Thursday",
            "time": "14:00 - 16:00",
            "room": "Lab-2",
            "faculty": "Dr. Y",
            "batch": "CSE 3rd Sem Div A (Batch 2)"
        }
    ]

    conflicts = detector.detect(assignments)
    assert len(conflicts) == 0
