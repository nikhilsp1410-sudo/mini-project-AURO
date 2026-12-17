import pytest
from app.dsa.graph import ConflictGraph
from app.dsa.bfs_impact import BFSImpactAnalyzer


@pytest.fixture
def sample_graph():
    graph = ConflictGraph()
    # Linear and branching structure: A1 - A2 - A3 - A4, with A2 - A5
    graph.add_vertex("A1")
    graph.add_vertex("A2")
    graph.add_vertex("A3")
    graph.add_vertex("A4")
    graph.add_vertex("A5")

    graph.add_edge("A1", "A2", "faculty")
    graph.add_edge("A2", "A3", "room")
    graph.add_edge("A3", "A4", "batch")
    graph.add_edge("A2", "A5", "faculty")
    return graph


def test_bfs_traversal_levels(sample_graph):
    analyzer = BFSImpactAnalyzer(sample_graph)
    impacted = analyzer.find_impacted("A1")

    # Convert to dict of id -> depth
    depths = dict(impacted)
    assert depths["A1"] == 0
    assert depths["A2"] == 1
    assert depths["A3"] == 2
    assert depths["A5"] == 2
    assert depths["A4"] == 3


def test_bfs_max_depth_radius(sample_graph):
    analyzer = BFSImpactAnalyzer(sample_graph)
    # Radius = 1: should only visit A1 and A2
    impacted = analyzer.find_impacted("A1", max_depth=1)
    visited_ids = [aid for aid, _ in impacted]

    assert "A1" in visited_ids
    assert "A2" in visited_ids
    assert "A3" not in visited_ids
    assert "A4" not in visited_ids
    assert "A5" not in visited_ids


def test_bfs_cycle_handling():
    graph = ConflictGraph()
    # Cycle: C1 - C2 - C3 - C1
    for c in ["C1", "C2", "C3"]:
        graph.add_vertex(c)
    graph.add_edge("C1", "C2", "room")
    graph.add_edge("C2", "C3", "faculty")
    graph.add_edge("C3", "C1", "batch")

    analyzer = BFSImpactAnalyzer(graph)
    impacted = analyzer.find_impacted("C1")

    # Must visit each node exactly once
    assert len(impacted) == 3
    assert set(aid for aid, _ in impacted) == {"C1", "C2", "C3"}


def test_bfs_multi_root():
    graph = ConflictGraph()
    for v in ["X1", "X2", "Y1", "Y2"]:
        graph.add_vertex(v)
    graph.add_edge("X1", "X2", "room")
    graph.add_edge("Y1", "Y2", "faculty")

    analyzer = BFSImpactAnalyzer(graph)
    impacted = analyzer.find_multi_root_impact(["X1", "Y1"], max_depth=1)
    depths = dict(impacted)

    assert depths["X1"] == 0
    assert depths["Y1"] == 0
    assert depths["X2"] == 1
    assert depths["Y2"] == 1
