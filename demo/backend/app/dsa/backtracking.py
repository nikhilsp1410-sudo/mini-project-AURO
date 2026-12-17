"""
Backtracking Search module for AURO Timetable Recovery.

Performs recursive search over affected recovery variables with
MRV (Minimum Remaining Values) ordering and Forward Checking lookahead pruning.
"""

from typing import Dict, List, Optional, Any
from app.dsa.csp import LocalizedCSP
from app.dsa.forward_checking import ForwardCheckingEngine


class BacktrackingSolver:
    """
    Solves localized timetable recovery CSP via recursive backtracking search.
    """

    def __init__(self, csp: LocalizedCSP):
        self.csp = csp
        self.fc = ForwardCheckingEngine(csp)
        self.max_solutions = 3

    def solve(self) -> Optional[Dict[str, Dict[str, Any]]]:
        """Find the first valid minimal-disruption recovery assignment."""
        solutions = self.solve_all(max_count=1)
        return solutions[0] if solutions else None

    def solve_all(self, max_count: int = 3) -> List[Dict[str, Dict[str, Any]]]:
        """Find up to max_count feasible alternative recovery solutions."""
        self.max_solutions = max_count
        unassigned = [str(a.get("assignment_id") or a.get("id")) for a in self.csp.affected]
        solutions = []
        self._backtrack(unassigned, solutions)
        return solutions

    def _select_unassigned_variable(self, unassigned: List[str]) -> str:
        """MRV heuristic: select variable with fewest remaining domain values."""
        return min(unassigned, key=lambda v: len(self.csp.domains.get(v, [])))

    def _backtrack(
        self,
        unassigned: List[str],
        solutions: List[Dict[str, Dict[str, Any]]]
    ) -> bool:
        if len(solutions) >= self.max_solutions:
            return True

        if not unassigned:
            # Complete consistent assignment found
            solutions.append(dict(self.csp.assignment))
            return len(solutions) >= self.max_solutions

        var = self._select_unassigned_variable(unassigned)
        remaining = [v for v in unassigned if v != var]

        # Try candidates in current domain
        candidates = list(self.csp.domains.get(var, []))

        for candidate in candidates:
            if not self.csp.is_consistent_with_current(var, candidate):
                continue

            # Assign
            self.csp.assignment[var] = candidate

            # Forward check
            is_valid = self.fc.prune(var, candidate, remaining)

            if is_valid:
                done = self._backtrack(remaining, solutions)
                if done:
                    return True

            # Undo step: rollback forward checking and unassign
            self.fc.rollback()
            self.csp.assignment.pop(var, None)

        return False
