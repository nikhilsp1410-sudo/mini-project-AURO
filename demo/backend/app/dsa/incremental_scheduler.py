"""
Incremental Scheduler module for AURO Timetable Recovery.

Orchestrates the entire minimal-disruption recovery workflow:
1. Identify affected timetable activities from an outage / incident.
2. Traverse ripple-effect impact via BFSImpactAnalyzer.
3. Prioritize recovery tasks using PriorityQueue.
4. Formulate the recovery subproblem as LocalizedCSP against fixed assignments.
5. Search feasible reassignments using BacktrackingSolver with ForwardCheckingEngine.
6. Rank candidate recovery options using Optimizer.
7. Validate all final proposals against ConstraintValidator before presentation.
"""

from typing import List, Dict, Any, Optional, Tuple
from app.dsa.graph import ConflictGraph, times_overlap
from app.dsa.bfs_impact import BFSImpactAnalyzer
from app.dsa.priority_queue import PriorityQueue, PriorityLevel
from app.dsa.hash_maps import HashMaps
from app.dsa.csp import LocalizedCSP
from app.dsa.backtracking import BacktrackingSolver
from app.dsa.optimizer import Optimizer
from app.dsa.constraint_validator import ConstraintValidator
from app.dsa.conflict_detector import ConflictDetector


class IncrementalScheduler:
    """
    End-to-end recovery engine for AURO schedule disruption management.
    """

    def __init__(
        self,
        graph: Optional[ConflictGraph] = None,
        rooms: Optional[List[Dict[str, Any]]] = None,
        faculty: Optional[List[Dict[str, Any]]] = None,
        batches: Optional[List[Dict[str, Any]]] = None,
        slots: Optional[List[Dict[str, Any]]] = None
    ):
        self.graph = graph or ConflictGraph()
        self.rooms = rooms or []
        self.faculty = faculty or []
        self.batches = batches or []
        self.slots = slots or []

        self.hash_maps = HashMaps()
        self.hash_maps.build_indexes(rooms=self.rooms, faculty=self.faculty, batches=self.batches)

        self.impact_analyzer = BFSImpactAnalyzer(self.graph)
        self.optimizer = Optimizer()
        self.validator = ConstraintValidator(self.rooms, self.faculty, self.batches)
        self.conflict_detector = ConflictDetector(self.graph)

    def identify_affected(
        self,
        resource_type: str,
        resource_id: str,
        assignments: List[Dict[str, Any]],
        day: Optional[str] = None,
        time_window: Optional[Tuple[str, str]] = None
    ) -> List[Dict[str, Any]]:
        """
        Identify assignments directly disrupted by a resource outage or absence.
        Supports filtering by day and time window (half-open overlap).
        """
        affected = []
        for a in assignments:
            # Check resource match
            match = False
            if resource_type in ("room", "room_id"):
                r = str(a.get("room_id") or a.get("room") or "")
                if r == resource_id:
                    match = True
            elif resource_type in ("faculty", "faculty_id"):
                f = str(a.get("faculty_id") or a.get("faculty") or "")
                if resource_id in [x.strip() for x in f.split("/")]:
                    match = True
            elif resource_type in ("batch", "batch_id"):
                b = str(a.get("batch_id") or a.get("batch") or a.get("divisionKey") or "")
                if b == resource_id:
                    match = True

            if not match:
                continue

            # Check day filter if specified
            if day:
                a_day = str(a.get("day") or a.get("day_of_week") or "")
                if a_day.lower() != day.lower():
                    continue

            # Check time window filter if specified
            if time_window:
                w_start, w_end = time_window
                t_str = a.get("time")
                if t_str and " - " in t_str:
                    a_start, a_end = [x.strip() for x in t_str.split(" - ")]
                else:
                    a_start = str(a.get("start_time") or a.get("start") or "")
                    a_end = str(a.get("end_time") or a.get("end") or "")

                if not times_overlap(w_start, w_end, a_start, a_end):
                    continue

            affected.append(a)

        return affected

    def find_cascade_impact(
        self,
        affected_ids: List[str],
        max_depth: int = 1
    ) -> List[Tuple[str, int]]:
        """
        Explore connected activities via BFS traversal on the ConflictGraph.
        Returns (activity_id, depth) tuples.
        """
        return self.impact_analyzer.find_multi_root_impact(affected_ids, max_depth=max_depth)

    def prioritize_recovery_tasks(
        self,
        tasks: List[Dict[str, Any]]
    ) -> PriorityQueue:
        """
        Queue recovery tasks into a Min-Heap PriorityQueue.
        Tasks can specify priority as an integer or PriorityLevel enum.
        """
        pq = PriorityQueue()
        for t in tasks:
            priority = t.get("priority", PriorityLevel.NORMAL)
            pq.push(t, priority=priority)
        return pq

    def reschedule(
        self,
        affected_activities: List[Dict[str, Any]],
        all_assignments: List[Dict[str, Any]],
        available_slots: Optional[List[Dict[str, Any]]] = None,
        available_rooms: Optional[List[Dict[str, Any]]] = None,
        max_alternatives: int = 3
    ) -> Dict[str, Any]:
        """
        Solve localized timetable recovery for affected activities.
        Preserves all fixed unaffected assignments.
        Returns ranked feasible alternatives with disruption scores.
        """
        slots = available_slots if available_slots is not None else self.slots
        rooms = available_rooms if available_rooms is not None else self.rooms

        # Build conflict graph from active timetable
        self.graph.build_from_assignments(all_assignments)
        self.hash_maps.build_indexes(assignments=all_assignments)

        affected_ids = {str(a.get("assignment_id") or a.get("id")) for a in affected_activities}
        original_by_id = {str(a.get("assignment_id") or a.get("id")): a for a in affected_activities}

        # Partition fixed vs affected
        fixed_assignments = [
            a for a in all_assignments
            if str(a.get("assignment_id") or a.get("id")) not in affected_ids
        ]

        if not affected_activities:
            return {
                "status": "NO_DISRUPTION",
                "affected_count": 0,
                "fixed_count": len(fixed_assignments),
                "alternatives": []
            }

        # Build Localized CSP
        csp = LocalizedCSP(
            affected_activities=affected_activities,
            fixed_assignments=fixed_assignments,
            available_slots=slots,
            available_rooms=rooms,
            graph=self.graph
        )

        # Solve with BacktrackingSolver and ForwardCheckingEngine
        solver = BacktrackingSolver(csp)
        raw_solutions = solver.solve_all(max_count=max_alternatives)

        if not raw_solutions:
            return {
                "status": "INFEASIBLE",
                "affected_count": len(affected_activities),
                "fixed_count": len(fixed_assignments),
                "message": "No feasible recovery assignment found satisfying all hard constraints.",
                "alternatives": []
            }

        # Validate complete candidate and rank by minimum disruption
        valid_ranked = []
        for sol in raw_solutions:
            # Build full candidate schedule
            candidate_full = list(fixed_assignments) + list(sol.values())

            # Constraint validation check
            validation_errors = self.validator.validate_all(candidate_full)
            if validation_errors:
                continue

            # Score disruption
            disruption_score = self.optimizer.score_solution(sol, original_by_id)

            changes = []
            for aid, candidate in sol.items():
                orig = original_by_id.get(aid, {})
                changes.append({
                    "assignment_id": aid,
                    "code": orig.get("code") or candidate.get("code"),
                    "subject": orig.get("subject") or candidate.get("subject"),
                    "batch": orig.get("batch") or orig.get("divisionKey") or candidate.get("batch"),
                    "faculty": orig.get("faculty") or candidate.get("faculty"),
                    "original": {
                        "day": orig.get("day") or orig.get("day_of_week"),
                        "time": orig.get("time"),
                        "room": orig.get("room") or orig.get("room_id")
                    },
                    "proposed": {
                        "day": candidate.get("day"),
                        "time": candidate.get("time"),
                        "room": candidate.get("room") or candidate.get("room_id")
                    }
                })

            valid_ranked.append({
                "plan": sol,
                "disruption_score": disruption_score,
                "reassigned_count": len(sol),
                "changes": changes
            })

        valid_ranked.sort(key=lambda x: x["disruption_score"])

        return {
            "status": "SUCCESS" if valid_ranked else "INFEASIBLE",
            "affected_count": len(affected_activities),
            "fixed_count": len(fixed_assignments),
            "alternatives": valid_ranked
        }
