"""
AURO Revised DSA Engine package.

Exposes the 7 Core DSA Components per AURO Revised DSA Engine Specification:
1. Conflict Graph (app.dsa.graph.ConflictGraph)
2. BFS Impact Analyzer (app.dsa.bfs_impact.BFSImpactAnalyzer)
3. Priority Queue (app.dsa.priority_queue.PriorityQueue, PriorityLevel)
4. Hash Maps (app.dsa.hash_maps.HashMaps)
5. Localized CSP (app.dsa.csp.LocalizedCSP)
6. Backtracking Solver (app.dsa.backtracking.BacktrackingSolver)
7. Forward Checking (app.dsa.forward_checking.ForwardCheckingEngine)

And supporting services:
- Conflict Detector (app.dsa.conflict_detector.ConflictDetector)
- Constraint Validator (app.dsa.constraint_validator.ConstraintValidator)
- Disruption Optimizer (app.dsa.optimizer.Optimizer)
- Incremental Scheduler (app.dsa.incremental_scheduler.IncrementalScheduler)
"""

from typing import List, Dict, Any, Optional

from app.dsa.graph import ConflictGraph, times_overlap
from app.dsa.bfs_impact import BFSImpactAnalyzer
from app.dsa.priority_queue import PriorityQueue, PriorityLevel
from app.dsa.hash_maps import HashMaps
from app.dsa.csp import LocalizedCSP
from app.dsa.backtracking import BacktrackingSolver
from app.dsa.forward_checking import ForwardCheckingEngine
from app.dsa.conflict_detector import ConflictDetector
from app.dsa.constraint_validator import ConstraintValidator
from app.dsa.optimizer import Optimizer
from app.dsa.incremental_scheduler import IncrementalScheduler


class DSAEngine:
    """
    Unified engine facade providing conflict detection, impact analysis,
    and minimal-disruption timetable recovery.
    """

    def __init__(
        self,
        rooms: Optional[List[Dict[str, Any]]] = None,
        faculty: Optional[List[Dict[str, Any]]] = None,
        batches: Optional[List[Dict[str, Any]]] = None,
        slots: Optional[List[Dict[str, Any]]] = None
    ):
        self.rooms = rooms or []
        self.faculty = faculty or []
        self.batches = batches or []
        self.slots = slots or []

        self.graph = ConflictGraph()
        self.hash_maps = HashMaps()
        self.hash_maps.build_indexes(rooms=self.rooms, faculty=self.faculty, batches=self.batches)
        self.pq = PriorityQueue()
        self.impact_analyzer = BFSImpactAnalyzer(self.graph)
        self.conflict_detector = ConflictDetector(self.graph)
        self.validator = ConstraintValidator(self.rooms, self.faculty, self.batches)
        self.optimizer = Optimizer()
        self.scheduler = IncrementalScheduler(
            graph=self.graph,
            rooms=self.rooms,
            faculty=self.faculty,
            batches=self.batches,
            slots=self.slots
        )

    def build_graph(self, assignments: List[Dict[str, Any]]):
        """Construct the conflict graph and update in-memory indexes."""
        self.graph.build_from_assignments(assignments)
        self.hash_maps.build_indexes(assignments=assignments)

    def detect_conflicts(self, assignments: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Identify actual temporal and resource collisions."""
        return self.conflict_detector.detect(assignments)

    def validate(self, assignments: List[Dict[str, Any]]) -> List[str]:
        """Validate timetable against hard constraints."""
        return self.validator.validate_all(assignments)

    def analyze_impact(self, start_id: str, max_depth: Optional[int] = None) -> List[tuple[str, int]]:
        """Traverse the conflict graph via BFS to find impacted activities."""
        return self.impact_analyzer.find_impacted(start_id, max_depth=max_depth)

    def recover(
        self,
        affected_activities: List[Dict[str, Any]],
        all_assignments: List[Dict[str, Any]],
        available_slots: Optional[List[Dict[str, Any]]] = None,
        available_rooms: Optional[List[Dict[str, Any]]] = None,
        max_alternatives: int = 3
    ) -> Dict[str, Any]:
        """Solve minimal-disruption recovery for affected activities."""
        return self.scheduler.reschedule(
            affected_activities=affected_activities,
            all_assignments=all_assignments,
            available_slots=available_slots,
            available_rooms=available_rooms,
            max_alternatives=max_alternatives
        )

    def rank_alternatives(
        self,
        alternatives: List[Dict[str, Dict[str, Any]]],
        original_assignments: Dict[str, Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Rank recovery alternatives by minimum disruption score."""
        return self.optimizer.rank_alternatives(alternatives, original_assignments)


__all__ = [
    "ConflictGraph",
    "times_overlap",
    "BFSImpactAnalyzer",
    "PriorityQueue",
    "PriorityLevel",
    "HashMaps",
    "LocalizedCSP",
    "BacktrackingSolver",
    "ForwardCheckingEngine",
    "ConflictDetector",
    "ConstraintValidator",
    "Optimizer",
    "IncrementalScheduler",
    "DSAEngine",
]
