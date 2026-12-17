import pytest
from app.dsa import (
    DSAEngine,
    ConflictGraph,
    BFSImpactAnalyzer,
    PriorityQueue,
    PriorityLevel,
    HashMaps,
    LocalizedCSP,
    BacktrackingSolver,
    ForwardCheckingEngine,
    ConflictDetector,
    ConstraintValidator,
    Optimizer,
    IncrementalScheduler,
)


def test_dsa_engine_exports():
    """Verify that all revised DSA components are cleanly exportable without DSATUR."""
    assert ConflictGraph is not None
    assert BFSImpactAnalyzer is not None
    assert PriorityQueue is not None
    assert PriorityLevel is not None
    assert HashMaps is not None
    assert LocalizedCSP is not None
    assert BacktrackingSolver is not None
    assert ForwardCheckingEngine is not None
    assert ConflictDetector is not None
    assert ConstraintValidator is not None
    assert Optimizer is not None
    assert IncrementalScheduler is not None
    assert DSAEngine is not None


def test_dsa_engine_facade_end_to_end():
    engine = DSAEngine()

    assignments = [
        {"assignment_id": "A1", "room": "CR-101", "faculty": "Dr. Smith", "batch": "CSE-A", "day": "Monday", "time": "09:00 - 10:00"},
        {"assignment_id": "A2", "room": "CR-101", "faculty": "Dr. Dave", "batch": "ECE-A", "day": "Monday", "time": "09:30 - 10:30"},
    ]

    engine.build_graph(assignments)
    assert len(engine.graph.vertices) == 2

    # Conflict detector should catch the room collision
    conflicts = engine.detect_conflicts(assignments)
    assert len(conflicts) == 1
    assert "room conflict" in conflicts[0]["reason"]

    # BFS Impact analysis from A1
    impacted = engine.analyze_impact("A1")
    assert len(impacted) == 2
