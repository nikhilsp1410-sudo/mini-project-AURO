"""
Optimizer module for AURO Timetable Recovery.

Evaluates alternative feasible recovery plans using a Minimum Disruption Objective Function:
Min Disruption = w_room * room_changes + w_time * time_changes + w_day * day_changes + w_locality * locality_penalty.
"""

from typing import List, Dict, Any, Optional


class Optimizer:
    """
    Scores and ranks candidate recovery solutions by minimal disruption.
    """

    def __init__(self, weights: Optional[Dict[str, float]] = None):
        self.weights = weights or {
            "room_change": 1.0,        # Moving to a different classroom
            "time_change": 2.0,        # Moving to a different hour on same day
            "day_change": 5.0,         # Moving to a different day of the week
            "faculty_change": 10.0,    # Reassigning faculty (high penalty)
            "building_change": 4.0,    # Moving to a different building block
        }

    def score_assignment(
        self,
        candidate: Dict[str, Any],
        original: Optional[Dict[str, Any]] = None
    ) -> float:
        """Calculate the disruption penalty for modifying a single activity."""
        if not original:
            return 0.0

        penalty = 0.0

        # Room change
        orig_room = original.get("room") or original.get("room_id")
        cand_room = candidate.get("room") or candidate.get("room_id")
        if orig_room and cand_room and orig_room != cand_room:
            penalty += self.weights["room_change"]

        # Day change
        orig_day = original.get("day") or original.get("day_of_week")
        cand_day = candidate.get("day") or candidate.get("day_of_week")
        if orig_day and cand_day and orig_day != cand_day:
            penalty += self.weights["day_change"]
        else:
            # Time slot change on same day
            orig_time = original.get("time") or original.get("start_time")
            cand_time = candidate.get("time") or candidate.get("start_time")
            if orig_time and cand_time and orig_time != cand_time:
                penalty += self.weights["time_change"]

        # Building locality change
        orig_bld = original.get("building")
        cand_bld = candidate.get("building")
        if orig_bld and cand_bld and orig_bld != cand_bld:
            penalty += self.weights["building_change"]

        return penalty

    def score_solution(
        self,
        recovery_plan: Dict[str, Dict[str, Any]],
        original_assignments: Dict[str, Dict[str, Any]]
    ) -> float:
        """Calculate the total disruption score across all recovery reassignments."""
        total_score = 0.0
        for aid, candidate in recovery_plan.items():
            orig = original_assignments.get(aid)
            total_score += self.score_assignment(candidate, orig)
        return total_score

    def rank_alternatives(
        self,
        alternatives: List[Dict[str, Dict[str, Any]]],
        original_assignments: Dict[str, Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Rank recovery alternatives in ascending order of disruption score."""
        ranked = []
        for plan in alternatives:
            score = self.score_solution(plan, original_assignments)
            ranked.append({
                "plan": plan,
                "disruption_score": score,
                "reassigned_count": len(plan)
            })

        return sorted(ranked, key=lambda x: x["disruption_score"])
