import pytest
from app.dsa.incremental_scheduler import IncrementalScheduler
from app.dsa.priority_queue import PriorityLevel


def test_identify_affected_room_outage_t6():
    """T6: Room becomes unavailable -> Affected activities identified."""
    scheduler = IncrementalScheduler()
    assignments = [
        {"assignment_id": "A1", "room": "CR-101", "day": "Monday", "time": "09:00 - 10:00"},
        {"assignment_id": "A2", "room": "CR-102", "day": "Monday", "time": "09:00 - 10:00"},
        {"assignment_id": "A3", "room": "CR-101", "day": "Monday", "time": "11:00 - 12:00"},
        {"assignment_id": "A4", "room": "CR-101", "day": "Tuesday", "time": "09:00 - 10:00"},
    ]

    # Outage of CR-101 on Monday only
    affected = scheduler.identify_affected(
        resource_type="room",
        resource_id="CR-101",
        assignments=assignments,
        day="Monday"
    )

    affected_ids = [a["assignment_id"] for a in affected]
    assert affected_ids == ["A1", "A3"]


def test_recovery_tasks_prioritization_t9():
    """T9: Multiple recovery jobs have different priorities -> Min-Heap priority queue orders them."""
    scheduler = IncrementalScheduler()
    tasks = [
        {"task_id": "T_Norm", "priority": PriorityLevel.NORMAL, "desc": "Next week maintenance"},
        {"task_id": "T_Emerg", "priority": PriorityLevel.EMERGENCY, "desc": "Power failure in lab"},
        {"task_id": "T_High", "priority": PriorityLevel.HIGH, "desc": "Faculty hospital visit"},
    ]

    pq = scheduler.prioritize_recovery_tasks(tasks)
    assert pq.pop()["task_id"] == "T_Emerg"
    assert pq.pop()["task_id"] == "T_High"
    assert pq.pop()["task_id"] == "T_Norm"


def test_end_to_end_reschedule_preserves_unaffected_t11():
    """
    T11: Unaffected activities exist outside the recovery scope -> They remain unchanged.
    End-to-end recovery finds an alternative room for the affected activity.
    """
    scheduler = IncrementalScheduler()

    all_assignments = [
        {
            "assignment_id": "A_Affected",
            "subject": "Database Management Systems",
            "type": "theory",
            "faculty": "Prof. Sharma",
            "batch": "CSE-A",
            "room": "CR-101",
            "day": "Monday",
            "time": "09:00 - 10:00",
            "duration": 1,
            "required_capacity": 50,
        },
        {
            "assignment_id": "A_Fixed1",
            "subject": "Data Structures",
            "type": "theory",
            "faculty": "Prof. Verma",
            "batch": "ECE-A",
            "room": "CR-102",
            "day": "Monday",
            "time": "09:00 - 10:00",
            "duration": 1,
            "required_capacity": 50,
        },
        {
            "assignment_id": "A_Fixed2",
            "subject": "Operating Systems",
            "type": "theory",
            "faculty": "Prof. Patil",
            "batch": "MECH-A",
            "room": "CR-103",
            "day": "Monday",
            "time": "09:00 - 10:00",
            "duration": 1,
            "required_capacity": 50,
        }
    ]

    # Outage: CR-101 is damaged; available rooms are CR-104 (spare) and CR-105 (spare)
    available_rooms = [
        {"room_id": "CR-104", "capacity": 60, "type": "classroom"},
        {"room_id": "CR-105", "capacity": 60, "type": "classroom"},
    ]
    available_slots = [
        {"slot_id": "S1", "day": "Monday", "start_time": "09:00", "end_time": "10:00", "duration": 1},
        {"slot_id": "S2", "day": "Monday", "start_time": "10:00", "end_time": "11:00", "duration": 1},
    ]

    affected = [all_assignments[0]]

    result = scheduler.reschedule(
        affected_activities=affected,
        all_assignments=all_assignments,
        available_slots=available_slots,
        available_rooms=available_rooms,
        max_alternatives=2
    )

    assert result["status"] == "SUCCESS"
    assert result["affected_count"] == 1
    assert result["fixed_count"] == 2
    assert len(result["alternatives"]) >= 1

    best_alternative = result["alternatives"][0]
    # Lowest disruption score should maintain same time (09:00-10:00) and change only room
    assert best_alternative["disruption_score"] == 1.0  # Only room change
    proposed_plan = best_alternative["plan"]
    assert "A_Affected" in proposed_plan
    assert proposed_plan["A_Affected"]["room_id"] in ["CR-104", "CR-105"]
    assert proposed_plan["A_Affected"]["day"] == "Monday"
    assert proposed_plan["A_Affected"]["time"] == "09:00 - 10:00"
