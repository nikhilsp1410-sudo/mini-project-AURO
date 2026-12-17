"""
Conflict Graph module for AURO Timetable Management.

Represents timetable activities as vertices and resource-sharing relationships
(faculty, room, student batch) as undirected edges with metadata.
"""

from typing import Dict, List, Set, Optional, Any, Tuple
from collections import defaultdict


def times_overlap(start_a: str, end_a: str, start_b: str, end_b: str) -> bool:
    """
    Check if two time intervals overlap using half-open comparison [start, end).
    An activity ending at 10:00 does NOT overlap with one starting at 10:00.
    """
    return start_a < end_b and start_b < end_a


class ConflictGraph:
    """
    Undirected graph where vertices are activities and edges represent
    potential or actual resource contention relationships.
    """

    def __init__(self):
        self.vertices: Dict[str, Dict[str, Any]] = {}
        self.edges: Dict[str, Set[str]] = defaultdict(set)
        self.edge_metadata: Dict[Tuple[str, str], Dict[str, Any]] = {}

    def add_vertex(self, activity_id: str, data: Optional[Dict[str, Any]] = None):
        """Register an activity vertex with its attributes."""
        self.vertices[activity_id] = data if data is not None else {}

    def remove_vertex(self, activity_id: str):
        """Remove an activity vertex and all incident edges."""
        if activity_id in self.vertices:
            del self.vertices[activity_id]

        for neighbor in list(self.edges.get(activity_id, set())):
            self.edges[neighbor].discard(activity_id)
            key = (min(activity_id, neighbor), max(activity_id, neighbor))
            self.edge_metadata.pop(key, None)

        self.edges.pop(activity_id, None)

    def add_edge(self, a: str, b: str, reasons: Any = None):
        """Add an undirected edge between activities a and b with resource conflict reasons."""
        if a == b:
            return
        if reasons is None:
            reasons_list = ["shared_resource"]
        elif isinstance(reasons, str):
            reasons_list = [reasons]
        else:
            reasons_list = list(reasons)

        self.edges[a].add(b)
        self.edges[b].add(a)
        key = (min(a, b), max(a, b))
        self.edge_metadata[key] = {
            "reasons": reasons_list,
            "reason_str": "; ".join(reasons_list)
        }

    def remove_edge(self, a: str, b: str):
        """Remove the edge between activities a and b."""
        self.edges[a].discard(b)
        self.edges[b].discard(a)
        key = (min(a, b), max(a, b))
        self.edge_metadata.pop(key, None)

    def get_neighbors(self, activity_id: str) -> Set[str]:
        """Return all adjacent activity IDs."""
        return self.edges.get(activity_id, set())

    def get_degree(self, activity_id: str) -> int:
        """Return the degree (number of incident edges) of a vertex."""
        return len(self.edges.get(activity_id, set()))

    def are_adjacent(self, a: str, b: str) -> bool:
        """Check if an edge exists between a and b."""
        return b in self.edges.get(a, set())

    def get_conflict_reason(self, a: str, b: str) -> Optional[str]:
        """Get human-readable explanation of why a and b share an edge."""
        key = (min(a, b), max(a, b))
        meta = self.edge_metadata.get(key)
        return meta.get("reason_str") if meta else None

    def build_from_assignments(self, assignments: List[Dict[str, Any]]):
        """
        Build the conflict graph from timetable assignments.
        Uses hash-based index grouping by resource (faculty, room, batch)
        to construct edges in O(V + E) rather than O(V^2).
        """
        self.vertices.clear()
        self.edges.clear()
        self.edge_metadata.clear()

        # Group activities by resource for efficient edge construction
        faculty_map = defaultdict(list)
        room_map = defaultdict(list)
        batch_map = defaultdict(list)

        for a in assignments:
            aid = str(a.get("assignment_id") or a.get("id"))
            self.add_vertex(aid, a)

            fac = a.get("faculty_id") or a.get("faculty")
            if fac:
                # Handle multi-faculty co-staffing
                fac_list = [f.strip() for f in str(fac).split('/')]
                for f in fac_list:
                    faculty_map[f].append(aid)

            room = a.get("room_id") or a.get("room")
            if room:
                room_map[room].append(aid)

            batch = a.get("batch_id") or a.get("batch") or a.get("divisionKey")
            if batch:
                batch_map[batch].append(aid)

        # Pairwise relationships by shared resource
        pair_reasons = defaultdict(list)

        for fac, aids in faculty_map.items():
            for i in range(len(aids)):
                for j in range(i + 1, len(aids)):
                    key = (min(aids[i], aids[j]), max(aids[i], aids[j]))
                    pair_reasons[key].append(f"shared faculty: {fac}")

        for room, aids in room_map.items():
            for i in range(len(aids)):
                for j in range(i + 1, len(aids)):
                    key = (min(aids[i], aids[j]), max(aids[i], aids[j]))
                    pair_reasons[key].append(f"shared room: {room}")

        for batch, aids in batch_map.items():
            for i in range(len(aids)):
                for j in range(i + 1, len(aids)):
                    key = (min(aids[i], aids[j]), max(aids[i], aids[j]))
                    pair_reasons[key].append(f"shared batch: {batch}")

        for (a, b), reasons in pair_reasons.items():
            self.add_edge(a, b, reasons)
