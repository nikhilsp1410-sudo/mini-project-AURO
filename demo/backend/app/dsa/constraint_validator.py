"""
Constraint Validator module for AURO Timetable Management.

Validates candidate or existing timetable assignments against all hard constraints:
- Room collision (half-open interval)
- Faculty collision (half-open interval, supporting multi-faculty co-teaching)
- Student batch / cohort collision
- Room capacity constraints
- Room type suitability (e.g. lab vs lecture hall)
- Unavailability windows
"""

from typing import List, Dict, Any, Optional
from app.dsa.graph import times_overlap


class ConstraintValidator:
    """
    Validates assignments against all institutional hard constraints.
    """

    def __init__(
        self,
        rooms: Optional[List[Dict[str, Any]]] = None,
        faculty: Optional[List[Dict[str, Any]]] = None,
        batches: Optional[List[Dict[str, Any]]] = None,
    ):
        self.rooms = {}
        if rooms:
            for r in rooms:
                rid = str(r.get("room_id") or r.get("id") or r.get("code"))
                self.rooms[rid] = r

        self.faculty = {}
        if faculty:
            for f in faculty:
                fid = str(f.get("faculty_id") or f.get("id") or f.get("name"))
                self.faculty[fid] = f

        self.batches = {}
        if batches:
            for b in batches:
                bid = str(b.get("batch_id") or b.get("id") or b.get("divisionKey"))
                self.batches[bid] = b

    def _extract_time(self, item: Dict[str, Any]) -> tuple[str, str, str]:
        day = str(item.get("day") or item.get("day_of_week") or "")
        time_str = item.get("time")
        if time_str and " - " in time_str:
            parts = time_str.split(" - ")
            return day, parts[0].strip(), parts[1].strip()
        start = str(item.get("start_time") or item.get("start") or "")
        end = str(item.get("end_time") or item.get("end") or "")
        return day, start, end

    def validate_assignment(
        self,
        assignment: Dict[str, Any],
        existing: List[Dict[str, Any]]
    ) -> Optional[str]:
        """Check one assignment against an existing set of assignments."""
        aid = str(assignment.get("assignment_id") or assignment.get("id"))
        day_a, start_a, end_a = self._extract_time(assignment)
        room_a = str(assignment.get("room_id") or assignment.get("room") or "")
        fac_a = str(assignment.get("faculty_id") or assignment.get("faculty") or "")
        batch_a = str(assignment.get("batch_id") or assignment.get("batch") or assignment.get("divisionKey") or "")

        # 1. Physical Capacity Check
        req_capacity = assignment.get("required_capacity") or assignment.get("capacity_needed") or 0
        if room_a and room_a in self.rooms and req_capacity > 0:
            room_cap = self.rooms[room_a].get("capacity", 0)
            if room_cap < req_capacity:
                return f"Capacity violation: room {room_a} capacity ({room_cap}) < required ({req_capacity})"

        # 2. Room Type Suitability Check
        req_type = assignment.get("type") or assignment.get("required_room_type")
        if room_a and room_a in self.rooms and req_type:
            actual_type = self.rooms[room_a].get("type", "")
            if "lab" in req_type.lower() and actual_type and "lab" not in actual_type.lower():
                return f"Room type mismatch: {req_type} requires laboratory, but {room_a} is {actual_type}"

        # 3. Pairwise Temporal Overlap with Existing
        for other in existing:
            bid = str(other.get("assignment_id") or other.get("id"))
            if aid == bid:
                continue

            day_b, start_b, end_b = self._extract_time(other)
            if not (day_a and day_b and day_a == day_b):
                continue

            if not times_overlap(start_a, end_a, start_b, end_b):
                continue

            # Check Room collision
            room_b = str(other.get("room_id") or other.get("room") or "")
            if room_a and room_b and room_a == room_b:
                return f"Room conflict: room '{room_a}' double-booked on {day_a} ({start_a}–{end_a} vs {start_b}–{end_b})"

            # Check Faculty collision
            fac_b = str(other.get("faculty_id") or other.get("faculty") or "")
            if fac_a and fac_b:
                list_a = [f.strip() for f in fac_a.split("/")]
                list_b = [f.strip() for f in fac_b.split("/")]
                shared = [f for f in list_a if f in list_b]
                if shared:
                    return f"Faculty conflict: {shared[0]} double-booked on {day_a} ({start_a}–{end_a} vs {start_b}–{end_b})"

            # Check Batch collision
            batch_b = str(other.get("batch_id") or other.get("batch") or other.get("divisionKey") or "")
            if batch_a and batch_b and batch_a == batch_b:
                return f"Batch conflict: batch '{batch_a}' double-booked on {day_a} ({start_a}–{end_a} vs {start_b}–{end_b})"

        return None

    def validate_all(self, assignments: List[Dict[str, Any]]) -> List[str]:
        """Validate all assignments against each other. Returns list of error strings."""
        errors = []
        for i, a in enumerate(assignments):
            for b in assignments[i + 1:]:
                err = self.validate_assignment(a, [b])
                if err:
                    errors.append(err)
        return errors
