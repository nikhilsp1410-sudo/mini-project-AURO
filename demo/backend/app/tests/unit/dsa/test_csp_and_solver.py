import pytest
from app.dsa.csp import LocalizedCSP
from app.dsa.backtracking import BacktrackingSolver
from app.dsa.forward_checking import ForwardCheckingEngine


def test_localized_csp_domain_filtering():
    affected = [{
        "assignment_id": "ACT-1",
        "subject": "Compiler Design Lab",
        "type": "lab",
        "required_capacity": 40,
        "faculty": "Prof. Alan",
        "batch": "CSE-A",
        "duration": 2,
    }]
    fixed = []
    slots = [
        {"slot_id": "S1", "day": "Monday", "start_time": "09:00", "end_time": "11:00", "duration": 2},
        {"slot_id": "S2", "day": "Monday", "start_time": "09:00", "end_time": "10:00", "duration": 1},  # Duration mismatch
    ]
    rooms = [
        {"room_id": "LH-1", "capacity": 100, "type": "classroom"},  # Lab mismatch
        {"room_id": "Lab-Tiny", "capacity": 20, "type": "lab"},      # Capacity too small
        {"room_id": "Lab-Good", "capacity": 60, "type": "lab"},      # Valid
    ]

    csp = LocalizedCSP(affected, fixed, slots, rooms)
    domain = csp.domains.get("ACT-1", [])

    assert len(domain) == 1
    assert domain[0]["room_id"] == "Lab-Good"
    assert domain[0]["slot_id"] == "S1"


def test_forward_checking_and_backtracking_t7_t8():
    """
    T7 & T8: Two activities A1 and A2 both need the Monday 09:00 - 10:00 slot.
    Available rooms: R101, R102.
    A1 can take either R101 or R102.
    A2 can ONLY take R101 (e.g. R102 is filtered out due to capacity).
    If A1 takes R101 first, Forward Checking prunes R101 from A2, causing domain wipeout.
    The solver must rollback and assign R102 to A1, then R101 to A2.
    """
    affected = [
        {
            "assignment_id": "A1",
            "subject": "Algorithms",
            "type": "theory",
            "required_capacity": 30,
            "faculty": "Prof. Cormen",
            "batch": "CSE-A",
            "duration": 1,
        },
        {
            "assignment_id": "A2",
            "subject": "Networks",
            "type": "theory",
            "required_capacity": 70,  # Requires R101 (capacity 80), cannot fit in R102 (capacity 50)
            "faculty": "Prof. Tanenbaum",
            "batch": "ECE-A",
            "duration": 1,
        }
    ]
    fixed = []
    slots = [
        {"slot_id": "S1", "day": "Monday", "start_time": "09:00", "end_time": "10:00", "duration": 1}
    ]
    rooms = [
        {"room_id": "R101", "capacity": 80, "type": "classroom"},
        {"room_id": "R102", "capacity": 50, "type": "classroom"},
    ]

    csp = LocalizedCSP(affected, fixed, slots, rooms)
    solver = BacktrackingSolver(csp)
    solution = solver.solve()

    assert solution is not None
    assert solution["A1"]["room_id"] == "R102"
    assert solution["A2"]["room_id"] == "R101"
    # Ensure they are in different rooms at the same time
    assert solution["A1"]["room_id"] != solution["A2"]["room_id"]
