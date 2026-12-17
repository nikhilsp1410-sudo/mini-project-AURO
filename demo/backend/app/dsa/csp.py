"""
Constraint Satisfaction Problem (CSP) module for AURO Localized Recovery.

Models the minimal-disruption recovery subproblem when an outage occurs:
- Variables: the set of affected activities
- Domains: valid candidate (slot, room) pairings
- Constraints: hard conflict avoidance against fixed timetable assignments
"""

from typing import Dict, List, Set, Optional, Any, Tuple
from app.dsa.graph import ConflictGraph, times_overlap


class LocalizedCSP:
    """
    Constraint Satisfaction Problem formulation for localized timetable recovery.
    """

    def __init__(
        self,
        affected_activities: List[Dict[str, Any]],
        fixed_assignments: List[Dict[str, Any]],
        available_slots: List[Dict[str, Any]],
        available_rooms: List[Dict[str, Any]],
        graph: Optional[ConflictGraph] = None
    ):
        self.affected = affected_activities
        self.fixed = fixed_assignments
        self.slots = available_slots
        self.rooms = available_rooms
        self.graph = graph or ConflictGraph()

        self.domains: Dict[str, List[Dict[str, Any]]] = {}
        self.assignment: Dict[str, Dict[str, Any]] = {}

        self._build_domains()

    def _extract_time(self, item: Dict[str, Any]) -> Tuple[str, str, str]:
        day = str(item.get("day") or item.get("day_of_week") or "")
        time_str = item.get("time")
        if time_str and " - " in time_str:
            parts = time_str.split(" - ")
            return day, parts[0].strip(), parts[1].strip()
        start = str(item.get("start_time") or item.get("start") or "")
        end = str(item.get("end_time") or item.get("end") or "")
        return day, start, end

    def _build_domains(self):
        """Construct valid (slot, room) domains for each affected activity."""
        for act in self.affected:
            aid = str(act.get("assignment_id") or act.get("id"))
            domain = []

            req_duration = act.get("duration", 1)
            req_type = str(act.get("type") or "theory").lower()
            req_capacity = act.get("required_capacity", 0)
            fac_id = str(act.get("faculty_id") or act.get("faculty") or "")
            batch_id = str(act.get("batch_id") or act.get("batch") or act.get("divisionKey") or "")

            for slot in self.slots:
                day, s_start, s_end = self._extract_time(slot)
                slot_dur = slot.get("duration", 1)
                if slot_dur != req_duration:
                    continue

                for room in self.rooms:
                    rid = str(room.get("room_id") or room.get("id") or room.get("code") or "")
                    room_cap = room.get("capacity", 120)
                    room_type = str(room.get("type", "")).lower()

                    # Capacity check
                    if req_capacity > 0 and room_cap < req_capacity:
                        continue

                    # Lab requirement check
                    if "lab" in req_type and room_type and "lab" not in room_type:
                        continue

                    candidate = {
                        "assignment_id": aid,
                        "slot_id": slot.get("slot_id") or slot.get("id"),
                        "day": day,
                        "start_time": s_start,
                        "end_time": s_end,
                        "time": f"{s_start} - {s_end}",
                        "duration": req_duration,
                        "room_id": rid,
                        "room": room.get("name") or rid,
                        "faculty_id": fac_id,
                        "faculty": fac_id,
                        "batch_id": batch_id,
                        "batch": batch_id,
                        "code": act.get("code", ""),
                        "subject": act.get("subject", ""),
                        "type": act.get("type", "theory"),
                        "original_slot": act.get("time"),
                        "original_room": act.get("room"),
                    }

                    # Fast check against fixed assignments
                    if self._is_candidate_consistent_with_fixed(candidate):
                        domain.append(candidate)

            self.domains[aid] = domain

    def _is_candidate_consistent_with_fixed(self, candidate: Dict[str, Any]) -> bool:
        """Verify that candidate does not clash with any fixed timetable assignments."""
        c_day, c_start, c_end = self._extract_time(candidate)
        c_fac = str(candidate.get("faculty") or "")
        c_room = str(candidate.get("room") or candidate.get("room_id") or "")
        c_batch = str(candidate.get("batch") or candidate.get("batch_id") or "")

        for f in self.fixed:
            f_day, f_start, f_end = self._extract_time(f)
            if c_day != f_day:
                continue

            if not times_overlap(c_start, c_end, f_start, f_end):
                continue

            # Room clash
            f_room = str(f.get("room") or f.get("room_id") or "")
            if c_room and f_room and c_room == f_room:
                return False

            # Faculty clash
            f_fac = str(f.get("faculty") or f.get("faculty_id") or "")
            if c_fac and f_fac:
                c_list = [x.strip() for x in c_fac.split("/")]
                f_list = [x.strip() for x in f_fac.split("/")]
                if any(x in f_list for x in c_list):
                    return False

            # Batch clash
            f_batch = str(f.get("batch") or f.get("batch_id") or f.get("divisionKey") or "")
            if c_batch and f_batch and c_batch == f_batch:
                return False

        return True

    def is_consistent_with_current(self, activity_id: str, candidate: Dict[str, Any]) -> bool:
        """Check if candidate is consistent with other already-assigned recovery variables."""
        c_day, c_start, c_end = self._extract_time(candidate)
        c_fac = str(candidate.get("faculty") or "")
        c_room = str(candidate.get("room") or candidate.get("room_id") or "")
        c_batch = str(candidate.get("batch") or candidate.get("batch_id") or "")

        for other_id, assigned in self.assignment.items():
            if other_id == activity_id:
                continue

            a_day, a_start, a_end = self._extract_time(assigned)
            if c_day != a_day:
                continue

            if not times_overlap(c_start, c_end, a_start, a_end):
                continue

            a_room = str(assigned.get("room") or assigned.get("room_id") or "")
            if c_room and a_room and c_room == a_room:
                return False

            a_fac = str(assigned.get("faculty") or "")
            if c_fac and a_fac:
                c_list = [x.strip() for x in c_fac.split("/")]
                a_list = [x.strip() for x in a_fac.split("/")]
                if any(x in a_list for x in c_list):
                    return False

            a_batch = str(assigned.get("batch") or assigned.get("batch_id") or "")
            if c_batch and a_batch and c_batch == a_batch:
                return False

        return True
