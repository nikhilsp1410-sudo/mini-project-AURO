import pytest
from app.dsa.graph import ConflictGraph, times_overlap


def test_times_overlap_half_open():
    # Exactly adjacent: [09:00, 10:00) and [10:00, 11:00) should NOT overlap
    assert not times_overlap("09:00", "10:00", "10:00", "11:00")
    assert not times_overlap("10:00", "11:00", "09:00", "10:00")

    # Overlapping: [09:00, 10:30) and [10:00, 11:00) SHOULD overlap
    assert times_overlap("09:00", "10:30", "10:00", "11:00")

    # Enclosed: [09:00, 12:00) and [10:00, 11:00)
    assert times_overlap("09:00", "12:00", "10:00", "11:00")

    # Disjoint
    assert not times_overlap("08:00", "09:00", "10:00", "11:00")


def test_conflict_graph_build_and_edges():
    graph = ConflictGraph()
    assignments = [
        {"assignment_id": "A1", "faculty": "Dr. Smith", "room": "CR-101", "batch": "CSE-A"},
        {"assignment_id": "A2", "faculty": "Dr. Smith", "room": "CR-102", "batch": "ECE-A"},
        {"assignment_id": "A3", "faculty": "Dr. Jones", "room": "CR-101", "batch": "MECH-A"},
        {"assignment_id": "A4", "faculty": "Dr. Dave", "room": "CR-105", "batch": "CSE-A"},
        {"assignment_id": "A5", "faculty": "Dr. Alice", "room": "CR-200", "batch": "CIVIL-A"},
    ]

    graph.build_from_assignments(assignments)

    assert len(graph.vertices) == 5
    # A1 shares faculty Dr. Smith with A2
    assert "A2" in graph.get_neighbors("A1")
    # A1 shares room CR-101 with A3
    assert "A3" in graph.get_neighbors("A1")
    # A1 shares batch CSE-A with A4
    assert "A4" in graph.get_neighbors("A1")

    # A5 shares nothing
    assert len(graph.get_neighbors("A5")) == 0
    assert graph.get_degree("A5") == 0


def test_conflict_graph_co_faculty():
    graph = ConflictGraph()
    assignments = [
        {"assignment_id": "Lab1", "faculty": "Dr. X / Dr. Y", "room": "Lab-1", "batch": "B1"},
        {"assignment_id": "Lec1", "faculty": "Dr. X", "room": "CR-1", "batch": "B2"},
    ]
    graph.build_from_assignments(assignments)
    assert "Lec1" in graph.get_neighbors("Lab1")
