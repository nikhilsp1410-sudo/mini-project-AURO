"""
Conflict Detector module for AURO Timetable Management.

Identifies actual temporal and resource conflicts between timetable assignments
using half-open interval overlap [start, end) and shared resource checks.
"""

from typing import List, Dict, Any, Optional
from app.dsa.graph import ConflictGraph, times_overlap


class ConflictDetector:
    """
    Detects actual schedule collisions (faculty, room, student batch)
    by confirming overlapping time intervals on the same day.
    """

    def __init__(self, graph: Optional[ConflictGraph] = None):
        self.graph = graph or ConflictGraph()

    def _extract_time(self, item: Dict[str, Any]) -> tuple[str, str, str]:
        """Extract (day, start_time, end_time) from an assignment record."""
        day = str(item.get("day") or item.get("day_of_week") or "")

        time_str = item.get("time")
        if time_str and " - " in time_str:
            parts = time_str.split(" - ")
            return day, parts[0].strip(), parts[1].strip()

        start = str(item.get("start_time") or item.get("start") or "")
        end = str(item.get("end_time") or item.get("end") or "")
        return day, start, end

    def detect(self, assignments: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Scan assignments and identify all actual collisions.
        Builds the ConflictGraph for neighbor analysis, then performs
        half-open interval checks across related pairs.
        """
        self.graph.build_from_assignments(assignments)
        conflicts = []

        # Map assignment_id -> assignment dictionary
        by_id = {}
        for a in assignments:
            aid = str(a.get("assignment_id") or a.get("id"))
            by_id[aid] = a

        # Check adjacent pairs in the conflict graph
        checked_pairs = set()

        for aid, neighbors in self.graph.edges.items():
            a = by_id.get(aid)
            if not a:
                continue
            day_a, start_a, end_a = self._extract_time(a)

            for nid in neighbors:
                pair_key = (min(aid, nid), max(aid, nid))
                if pair_key in checked_pairs:
                    continue
                checked_pairs.add(pair_key)

                b = by_id.get(nid)
                if not b:
                    continue
                day_b, start_b, end_b = self._extract_time(b)

                # Same day and overlapping interval?
                if day_a and day_b and day_a == day_b:
                    if times_overlap(start_a, end_a, start_b, end_b):
                        # Verify the specific contention reasons
                        reasons = []

                        # Faculty contention (handle multi-faculty co-teaching)
                        fac_a = str(a.get("faculty_id") or a.get("faculty") or "")
                        fac_b = str(b.get("faculty_id") or b.get("faculty") or "")
                        if fac_a and fac_b:
                            list_a = [f.strip() for f in fac_a.split("/")]
                            list_b = [f.strip() for f in fac_b.split("/")]
                            shared_fac = [f for f in list_a if f in list_b]
                            if shared_fac:
                                reasons.append(f"faculty conflict ({', '.join(shared_fac)})")

                        # Room contention
                        room_a = str(a.get("room_id") or a.get("room") or "")
                        room_b = str(b.get("room_id") or b.get("room") or "")
                        if room_a and room_b and room_a == room_b:
                            reasons.append(f"room conflict ({room_a})")

                        # Batch contention (excluding disjoint sub-batches like Batch 1 vs Batch 2)
                        batch_a = str(a.get("batch_id") or a.get("batch") or a.get("divisionKey") or "")
                        batch_b = str(b.get("batch_id") or b.get("batch") or b.get("divisionKey") or "")
                        if batch_a and batch_b and batch_a == batch_b:
                            reasons.append(f"batch conflict ({batch_a})")
                        elif batch_a and batch_b:
                            is_disjoint = (
                                ("batch 1" in batch_a.lower() and "batch 2" in batch_b.lower()) or
                                ("batch 2" in batch_a.lower() and "batch 1" in batch_b.lower())
                            )
                            # Same division but full class conflict
                            if not is_disjoint and a.get("division") and a.get("division") == b.get("division"):
                                if a.get("department") == b.get("department") and a.get("year") == b.get("year"):
                                    reasons.append(f"cohort conflict ({batch_a} vs {batch_b})")

                        if reasons:
                            conflicts.append({
                                "activity_a": aid,
                                "activity_b": nid,
                                "day": day_a,
                                "time_a": f"{start_a} - {end_a}",
                                "time_b": f"{start_b} - {end_b}",
                                "reason": "; ".join(reasons),
                                "conflict_types": reasons,
                            })

        return conflicts

    def get_affected(self, activity_id: str) -> List[str]:
        """Return all adjacent activities from the conflict graph."""
        return list(self.graph.get_neighbors(activity_id))

    def detect_resource_outage_impact(
        self,
        resource_type: str,
        resource_id: str,
        assignments: List[Dict[str, Any]],
        outage_day: Optional[str] = None,
        outage_start: Optional[str] = None,
        outage_end: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Identify activities directly disrupted when a specific room or faculty
        becomes unavailable.
        """
        impacted = []
        for a in assignments:
            day, start, end = self._extract_time(a)
            matches_resource = False

            if resource_type in ("faculty", "faculty_id"):
                fac = str(a.get("faculty_id") or a.get("faculty") or "")
                fac_list = [f.strip() for f in fac.split("/")]
                matches_resource = resource_id in fac_list or any(resource_id.lower() in f.lower() for f in fac_list)

            elif resource_type in ("room", "room_id"):
                room = str(a.get("room_id") or a.get("room") or "")
                matches_resource = (room == resource_id or resource_id.lower() in room.lower())

            if matches_resource:
                if outage_day and day != outage_day:
                    continue
                if outage_start and outage_end and not times_overlap(start, end, outage_start, outage_end):
                    continue
                impacted.append(a)

        return impacted


    def detect_resource_outage_impact(
        self,
        resource_type: str,
        resource_id: str,
        assignments: List[Dict[str, Any]],
        outage_day: Optional[str] = None,
        outage_start: Optional[str] = None,
        outage_end: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Identify activities directly disrupted when a specific room or faculty
        becomes unavailable.
        """
        impacted = []
        for a in assignments:
            day, start, end = self._extract_time(a)
            matches_resource = False

            if resource_type in ("faculty", "faculty_id"):
                fac = str(a.get("faculty_id") or a.get("faculty") or "")
                fac_list = [f.strip() for f in fac.split("/")]
                matches_resource = resource_id in fac_list or any(resource_id.lower() in f.lower() for f in fac_list)

            elif resource_type in ("room", "room_id"):
                room = str(a.get("room_id") or a.get("room") or "")
                matches_resource = (room == resource_id or resource_id.lower() in room.lower())

            if matches_resource:
                if outage_day and day != outage_day:
                    continue
                if outage_start and outage_end and not times_overlap(start, end, outage_start, outage_end):
                    continue
                impacted.append(a)

        return impacted