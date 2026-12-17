"""
Forward Checking Constraint Propagation module for AURO.

Prunes conflicting candidate values from the domains of unassigned recovery variables
to prevent exploring dead-end search branches. Supports undo rollback for backtracking.
"""

from typing import Dict, List, Any, Tuple, Optional
from app.dsa.graph import times_overlap


class ForwardCheckingEngine:
    """
    Lookahead constraint propagation engine.
    """

    def __init__(self, csp):
        self.csp = csp
        # Stack of pruned entries: (variable_id, pruned_candidate)
        self.undo_stack: List[List[Tuple[str, Dict[str, Any]]]] = []

    def prune(
        self,
        assigned_var: str,
        assigned_val: Dict[str, Any],
        unassigned_vars: List[str]
    ) -> bool:
        """
        Prune invalid candidates from unassigned variables.
        Returns False if any unassigned variable has its domain wiped out (domain wipeout failure).
        """
        pruned_this_step = []

        a_day = assigned_val.get("day")
        a_start = assigned_val.get("start_time")
        a_end = assigned_val.get("end_time")
        a_room = assigned_val.get("room")
        a_fac = assigned_val.get("faculty")
        a_batch = assigned_val.get("batch")

        for other_var in unassigned_vars:
            remaining_domain = []
            for candidate in self.csp.domains.get(other_var, []):
                c_day = candidate.get("day")
                c_start = candidate.get("start_time")
                c_end = candidate.get("end_time")

                conflict = False
                if a_day == c_day and times_overlap(a_start, a_end, c_start, c_end):
                    if a_room and a_room == candidate.get("room"):
                        conflict = True
                    elif a_fac and a_fac == candidate.get("faculty"):
                        conflict = True
                    elif a_batch and a_batch == candidate.get("batch"):
                        conflict = True

                if conflict:
                    pruned_this_step.append((other_var, candidate))
                else:
                    remaining_domain.append(candidate)

            self.csp.domains[other_var] = remaining_domain

            # Domain wipeout detected
            if len(remaining_domain) == 0:
                self.undo_stack.append(pruned_this_step)
                return False

        self.undo_stack.append(pruned_this_step)
        return True

    def rollback(self):
        """Restore domains pruned during the most recent forward check step."""
        if not self.undo_stack:
            return

        pruned_items = self.undo_stack.pop()
        for var_id, candidate in pruned_items:
            self.csp.domains.setdefault(var_id, []).append(candidate)
