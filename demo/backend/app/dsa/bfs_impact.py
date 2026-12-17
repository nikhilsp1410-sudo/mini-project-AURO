"""
Breadth-First Search (BFS) Impact Analysis module for AURO.

Performs level-by-level exploration of the Conflict Graph to identify
direct and ripple-effect activities affected by a resource outage or disruption.
"""

from collections import deque
from typing import Dict, List, Set, Optional, Tuple, Any
from app.dsa.graph import ConflictGraph


class BFSImpactAnalyzer:
    """
    Analyzes the ripple effect of resource disruptions using level-order BFS traversal.
    """

    def __init__(self, graph: ConflictGraph):
        self.graph = graph

    def find_impacted(
        self,
        start_activity_id: str,
        max_depth: Optional[int] = None
    ) -> List[Tuple[str, int]]:
        """
        Traverse the conflict graph starting from an affected activity.
        Returns a list of (activity_id, depth) tuples in traversal order.
        Depth 0 is the start node, Depth 1 are direct neighbors, etc.
        """
        if start_activity_id not in self.graph.vertices:
            return []

        visited: Set[str] = {start_activity_id}
        queue: deque = deque([(start_activity_id, 0)])
        result: List[Tuple[str, int]] = []

        while queue:
            current_id, depth = queue.popleft()
            result.append((current_id, depth))

            if max_depth is not None and depth >= max_depth:
                continue

            # Deterministic neighbor order for testability
            neighbors = sorted(list(self.graph.get_neighbors(current_id)))
            for neighbor_id in neighbors:
                if neighbor_id not in visited:
                    visited.add(neighbor_id)
                    queue.append((neighbor_id, depth + 1))

        return result

    def find_multi_root_impact(
        self,
        start_activity_ids: List[str],
        max_depth: Optional[int] = None
    ) -> List[Tuple[str, int]]:
        """
        Multi-source BFS for when multiple activities are disrupted simultaneously
        (e.g., an entire room out of commission for a full day).
        """
        visited: Set[str] = set()
        queue: deque = deque()
        result: List[Tuple[str, int]] = []

        for aid in sorted(start_activity_ids):
            if aid in self.graph.vertices and aid not in visited:
                visited.add(aid)
                queue.append((aid, 0))

        while queue:
            current_id, depth = queue.popleft()
            result.append((current_id, depth))

            if max_depth is not None and depth >= max_depth:
                continue

            neighbors = sorted(list(self.graph.get_neighbors(current_id)))
            for neighbor_id in neighbors:
                if neighbor_id not in visited:
                    visited.add(neighbor_id)
                    queue.append((neighbor_id, depth + 1))

        return result
