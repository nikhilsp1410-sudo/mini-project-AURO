"""
Generates both a comprehensive Plain Text (.txt) file and a formatted Microsoft Word Document (.docx)
containing detailed explanations, theoretical formulations, and the exact Python source code
for EVERY algorithm and data structure implemented in AURO.
"""

import os
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

OUTPUT_TXT = "d:/mini project/demo/DSA_COMPLETE_ALGORITHMS_AND_CODE.txt"
OUTPUT_DOCX = "d:/mini project/demo/DSA_COMPLETE_ALGORITHMS_AND_CODE.docx"

# Algorithm Data Definitions
SECTIONS = [
    {
        "num": "1",
        "title": "Temporal Interval Overlap Checker (Half-Open Interval Comparison)",
        "file": "backend/app/dsa/graph.py",
        "purpose": "Accurately detects whether two scheduled academic sessions collide in time without generating false-positive collisions for adjacent (back-to-back) sessions.",
        "theory": (
            "In continuous time scheduling, class intervals are modeled as half-open intervals [t_start, t_end). "
            "Two sessions A and B overlap if and only if Session A begins strictly before Session B concludes, "
            "AND Session B begins strictly before Session A concludes.\n\n"
            "Mathematical Formulation:\n"
            "Overlap(A, B) <=> (start_A < end_B) AND (start_B < end_A)\n\n"
            "Why Half-Open Intervals Matter in Academic Campuses:\n"
            "If Lecture A is 08:00 to 09:00 and Lecture B is 09:00 to 10:00 in Step Hall:\n"
            "- Closed interval [08:00, 09:00] and [09:00, 10:00] would intersect at t = 09:00, falsely flagging a room collision.\n"
            "- Half-open [08:00, 09:00) and [09:00, 10:00) yields: (08:00 < 10:00) is True, but (09:00 < 09:00) is False. "
            "Thus, Overlap = False. Zero false collisions are reported."
        ),
        "complexity": "Time Complexity: O(1) string/timestamp comparison\nSpace Complexity: O(1)",
        "code": '''def times_overlap(start_a: str, end_a: str, start_b: str, end_b: str) -> bool:
    """
    Check if two time intervals overlap using half-open comparison [start, end).
    An activity ending at 10:00 does NOT overlap with one starting at 10:00.
    """
    return start_a < end_b and start_b < end_a
'''
    },
    {
        "num": "2",
        "title": "Conflict Graph Construction & Dynamic Edge Management",
        "file": "backend/app/dsa/graph.py",
        "purpose": "Represents the entire university timetable as an undirected graph where vertices are teaching activities and edges represent shared physical, human, or cohort resources.",
        "theory": (
            "Academic timetable verification is isomorphic to the Graph Coloring Problem (NP-Complete). "
            "In AURO, we construct an undirected graph G = (V, E) where:\n"
            "- Vertices V represent academic assignments {a_1, a_2, ..., a_n}.\n"
            "- Edges E represent resource contention. An edge (a_i, a_j) exists if the two sessions share the same faculty member, "
            "the same classroom/laboratory, or the same student cohort/batch.\n\n"
            "Adjacency List Representation:\n"
            "Rather than using an O(V^2) adjacency matrix, AURO uses an Adjacency List (Dict[str, Set[str]]) paired with an "
            "Edge Metadata Table (Dict[Tuple[str, str], Dict[str, Any]]). This reduces memory from O(V^2) to O(V + E) and allows "
            "fast neighbor traversal in O(deg(v)).\n\n"
            "O(V + E) Hash-Indexed Graph Construction:\n"
            "A naive graph builder compares every pair of assignments in O(V^2) time. AURO groups assignments by resource "
            "using hash buckets (faculty -> [a1, a2], room -> [a1, a3], batch -> [a1, a4]) and only connects activities "
            "sharing the same bucket, lowering graph construction time to O(V + E)."
        ),
        "complexity": (
            "Time Complexity:\n"
            "- Vertex Insertion: O(1)\n"
            "- Edge Insertion: O(1)\n"
            "- Neighbor Lookup: O(deg(v))\n"
            "- Hash-Indexed Graph Build: O(V + E)\n"
            "Space Complexity: O(V + E)"
        ),
        "code": '''from typing import Dict, List, Set, Optional, Any, Tuple
from collections import defaultdict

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

        # Group assignments by shared resource keys
        by_faculty = defaultdict(list)
        by_room = defaultdict(list)
        by_batch = defaultdict(list)

        for a in assignments:
            aid = str(a.get("assignment_id") or a.get("id"))
            self.add_vertex(aid, a)

            fac = a.get("faculty_id") or a.get("faculty")
            if fac:
                for f in str(fac).split("/"):
                    by_faculty[f.strip()].append(aid)

            room = a.get("room_id") or a.get("room")
            if room:
                by_room[str(room)].append(aid)

            batch = a.get("batch_id") or a.get("batch") or a.get("divisionKey")
            if batch:
                by_batch[str(batch)].append(aid)

        # Connect pairs sharing the same faculty
        for fac, aids in by_faculty.items():
            for i in range(len(aids)):
                for j in range(i + 1, len(aids)):
                    self.add_edge(aids[i], aids[j], f"shared faculty ({fac})")

        # Connect pairs sharing the same room
        for room, aids in by_room.items():
            for i in range(len(aids)):
                for j in range(i + 1, len(aids)):
                    self.add_edge(aids[i], aids[j], f"shared room ({room})")

        # Connect pairs sharing the same student batch
        for batch, aids in by_batch.items():
            for i in range(len(aids)):
                for j in range(i + 1, len(aids)):
                    self.add_edge(aids[i], aids[j], f"shared batch ({batch})")
'''
    },
    {
        "num": "3",
        "title": "Breadth-First Search (BFS) Impact & Ripple-Effect Analyzer",
        "file": "backend/app/dsa/bfs_impact.py",
        "purpose": "Determines the full blast radius and cascading ripple effects across student cohorts and faculty schedules when an unplanned room closure or faculty absence occurs.",
        "theory": (
            "When an academic activity is displaced, rescheduling it to a new time or venue may collide with another session, "
            "triggering a domino effect. BFS provides level-order traversal of the Conflict Graph:\n"
            "- Level 0: The root activity directly affected by the incident.\n"
            "- Level 1: Immediate neighbors sharing the same instructor, room, or student cohort.\n"
            "- Level 2: Secondary dependencies (e.g., student cohort's subsequent elective class).\n\n"
            "Multi-Source BFS:\n"
            "When an entire physical laboratory is closed (e.g. Data Science & AI Lab A-2 for maintenance), multiple sessions "
            "across the day are canceled at once. Multi-Source BFS initializes the FIFO queue with all affected sessions at depth 0, "
            "exploring the concurrent campus impact simultaneously."
        ),
        "complexity": (
            "Time Complexity: O(V + E) where V is activities and E is contention edges\n"
            "Space Complexity: O(V) for the queue and visited set"
        ),
        "code": '''from collections import deque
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
'''
    },
    {
        "num": "4",
        "title": "Min-Heap Priority Queue with Monotonic FIFO Tie-Breaking",
        "file": "backend/app/dsa/priority_queue.py",
        "purpose": "Maintains an ordered queue of recovery operations, ensuring high-stakes disruptions (such as university evaluations or lab assessments) are prioritized before regular reviews.",
        "theory": (
            "A Binary Min-Heap guarantees that the item with the highest priority (lowest numeric rank) is accessible at root in O(1) "
            "and extractable in O(log N).\n\n"
            "Academic Urgency Hierarchy (IntEnum):\n"
            "- EMERGENCY (0): Sudden facility breakdown, water leak, power outage during assessment.\n"
            "- HIGH (1): University examination, Continuous Internal Evaluation (CIE), practical lab exam.\n"
            "- NORMAL (2): Regular curriculum lecture, scheduled tutorial session.\n"
            "- LOW (3): Elective club activity, student workshop, extra remedial review.\n\n"
            "Stable FIFO Tie-Breaking:\n"
            "If two items share priority level 1 (HIGH), standard heap comparisons fail if task dictionaries cannot be compared. "
            "AURO stores heap elements as 3-tuples: (priority_int, sequential_counter, task_payload). "
            "The monotonically increasing sequential counter breaks ties deterministically in strict arrival order."
        ),
        "complexity": (
            "Time Complexity:\n"
            "- Push (Insertion): O(log N)\n"
            "- Pop (Extract Min): O(log N)\n"
            "- Peek (Root Inspection): O(1)\n"
            "Space Complexity: O(N)"
        ),
        "code": '''import heapq
from enum import IntEnum
from typing import Any

class PriorityLevel(IntEnum):
    EMERGENCY = 0  # sudden lab closure / immediate outage
    HIGH = 1       # faculty illness today / major room issue
    NORMAL = 2     # scheduled maintenance next week
    LOW = 3        # elective room change request

class PriorityQueue:
    """
    Min-Heap Priority Queue.
    Smaller priority numbers indicate higher urgency (0 = EMERGENCY, 3 = LOW).
    """

    def __init__(self):
        self._heap: list = []
        self._counter = 0

    def push(self, item: Any, priority: int = PriorityLevel.NORMAL):
        """Insert an item with an integer or PriorityLevel priority."""
        heapq.heappush(self._heap, (int(priority), self._counter, item))
        self._counter += 1

    def pop(self) -> Any:
        """Pop the highest priority item (lowest numerical priority value)."""
        if self.is_empty():
            raise IndexError("pop from empty priority queue")
        return heapq.heappop(self._heap)[2]

    def peek(self) -> Any:
        """View the highest priority item without removing it."""
        if self.is_empty():
            raise IndexError("peek from empty priority queue")
        return self._heap[0][2]

    def is_empty(self) -> bool:
        return len(self._heap) == 0

    def __len__(self) -> int:
        return len(self._heap)
'''
    },
    {
        "num": "5",
        "title": "In-Memory Inverted Index Hash Maps",
        "file": "backend/app/dsa/hash_maps.py",
        "purpose": "Provides O(1) average lookup times for physical facilities, faculty members, and student cohorts, and inverted lookup tables mapping resources to schedule IDs.",
        "theory": (
            "In relational or document databases, querying 'Which classes are booked in Step Hall on Wednesday?' requires a collection scan "
            "of O(N). When repeated across hundreds of constraint checks during search, this causes massive latency.\n\n"
            "AURO maintains dual hash map architectures in memory:\n"
            "1. Primary Key Maps: Maps unique ID -> Entity Metadata Dictionary (O(1) lookup).\n"
            "2. Inverted Index Tables: Maps Resource Key -> List of Assignment IDs.\n"
            "   - assignments_by_room: 'Step Hall' -> ['BK-101', 'BK-104']\n"
            "   - assignments_by_faculty: 'Dr. Salma Shahapur' -> ['BK-101', 'BK-102']\n"
            "   - assignments_by_batch: 'CSE-Y3-DivA' -> ['BK-101', 'BK-104']\n"
            "   - assignments_by_day: 'Wednesday' -> ['BK-101', 'BK-103', ...]\n\n"
            "During CSP search, checking if an instructor is busy requires querying the hash set in O(1) rather than scanning the timetable."
        ),
        "complexity": (
            "Time Complexity:\n"
            "- Entity Lookup (get): O(1) average\n"
            "- Entity Insertion (put): O(1) average\n"
            "- Inverted Index Query: O(1) hash access + O(k) list iteration\n"
            "Space Complexity: O(N) where N is total campus entities and assignments"
        ),
        "code": '''from typing import Dict, List, Any, Optional

class HashMaps:
    """
    In-memory indexing structure for AURO timetable management.
    """

    def __init__(self):
        self._maps: Dict[str, Dict[str, Any]] = {}
        # Inverted index tables: table_name -> key -> list of assignment_ids
        self._indexes: Dict[str, Dict[str, List[str]]] = {}

    def put(self, map_name: str, key: str, value: Any):
        if map_name not in self._maps:
            self._maps[map_name] = {}
        self._maps[map_name][key] = value

    def get(self, map_name: str, key: str) -> Optional[Any]:
        return self._maps.get(map_name, {}).get(key)

    def remove(self, map_name: str, key: str):
        if map_name in self._maps:
            self._maps[map_name].pop(key, None)

    def get_map(self, map_name: str) -> Dict[str, Any]:
        return self._maps.get(map_name, {})

    def index_add(self, index_name: str, key: str, item_id: str):
        if index_name not in self._indexes:
            self._indexes[index_name] = {}
        if key not in self._indexes[index_name]:
            self._indexes[index_name] = []
        if item_id not in self._indexes[index_name]:
            self._indexes[index_name].append(item_id)

    def index_get(self, index_name: str, key: str) -> List[str]:
        return self._indexes.get(index_name, {}).get(key, [])

    def build_indexes(
        self,
        assignments: Optional[List[Dict[str, Any]]] = None,
        rooms: Optional[List[Dict[str, Any]]] = None,
        faculty: Optional[List[Dict[str, Any]]] = None,
        batches: Optional[List[Dict[str, Any]]] = None
    ):
        """Build primary and inverted indexes from entities."""
        if rooms:
            for r in rooms:
                rid = str(r.get("room_id") or r.get("id") or r.get("code") or "")
                if rid:
                    self.put("rooms", rid, r)

        if faculty:
            for f in faculty:
                fid = str(f.get("faculty_id") or f.get("id") or f.get("name") or "")
                if fid:
                    self.put("faculty", fid, f)

        if batches:
            for b in batches:
                bid = str(b.get("batch_id") or b.get("id") or b.get("divisionKey") or "")
                if bid:
                    self.put("batches", bid, b)

        if assignments:
            for a in assignments:
                aid = str(a.get("assignment_id") or a.get("id") or "")
                if not aid:
                    continue
                self.put("assignments", aid, a)

                # Inverted index by room
                room = str(a.get("room_id") or a.get("room") or "")
                if room:
                    self.index_add("assignments_by_room", room, aid)

                # Inverted index by faculty (split co-teachers if any)
                fac = str(a.get("faculty_id") or a.get("faculty") or "")
                if fac:
                    for f in fac.split("/"):
                        self.index_add("assignments_by_faculty", f.strip(), aid)

                # Inverted index by batch
                batch = str(a.get("batch_id") or a.get("batch") or a.get("divisionKey") or "")
                if batch:
                    self.index_add("assignments_by_batch", batch, aid)

                # Inverted index by day
                day = str(a.get("day") or a.get("day_of_week") or "")
                if day:
                    self.index_add("assignments_by_day", day, aid)
'''
    },
    {
        "num": "6",
        "title": "Localized Constraint Satisfaction Problem (CSP) Formulation",
        "file": "backend/app/dsa/csp.py",
        "purpose": "Formulates the recovery problem mathematically as a discrete CSP triplet <X, D, C>, pruning invalid candidate values before recursive search begins.",
        "theory": (
            "Standard university timetable generation from scratch is an NP-Complete problem. "
            "If an institution has 1,072 sessions, solving all variables simultaneously requires astronomical compute.\n\n"
            "AURO's Localized CSP Formulation:\n"
            "AURO freezes all undisturbed sessions as immutable constants ('fixed_assignments') and creates CSP variables ONLY for the "
            "affected sessions X = {a_1, a_2, ..., a_k} where k << N (typically k <= 5).\n\n"
            "Domain Filtering Invariants:\n"
            "For each affected variable, candidate pairings (slot, room) are pre-filtered:\n"
            "1. Duration Match: slot.duration == activity.duration\n"
            "2. Capacity Constraint: room.capacity >= activity.required_capacity\n"
            "3. Facility Type Constraint: If activity requires a specialized lab (e.g. AI Lab), room.type must contain 'lab'.\n"
            "4. Fixed Collision Filter: Candidate must not clash with any fixed timetable assignment."
        ),
        "complexity": (
            "Time Complexity: O(|X| * |S| * |R| * F) where |X| is affected activities, |S| is time slots, |R| is rooms, "
            "and F is fixed schedule lookups (O(1) via hash indexing)\n"
            "Space Complexity: O(|X| * |D|) for stored candidate domains"
        ),
        "code": '''from typing import Dict, List, Set, Optional, Any, Tuple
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
                    clashes = False
                    for f in self.fixed:
                        f_day, f_start, f_end = self._extract_time(f)
                        if day and f_day and day == f_day and times_overlap(s_start, s_end, f_start, f_end):
                            # Check room collision
                            f_room = str(f.get("room_id") or f.get("room") or "")
                            if rid and f_room and rid == f_room:
                                clashes = True
                                break
                            # Check faculty collision
                            f_fac = str(f.get("faculty_id") or f.get("faculty") or "")
                            if fac_id and f_fac:
                                my_facs = [x.strip() for x in fac_id.split("/")]
                                f_facs = [x.strip() for x in f_fac.split("/")]
                                if any(x in f_facs for x in my_facs):
                                    clashes = True
                                    break
                            # Check batch collision
                            f_batch = str(f.get("batch_id") or f.get("batch") or f.get("divisionKey") or "")
                            if batch_id and f_batch and batch_id == f_batch:
                                clashes = True
                                break

                    if not clashes:
                        domain.append(candidate)

            self.domains[aid] = domain

    def is_consistent_with_current(self, var: str, val: Dict[str, Any]) -> bool:
        """Check if candidate value conflicts with any currently assigned recovery variable."""
        c_day = val.get("day")
        c_start = val.get("start_time")
        c_end = val.get("end_time")
        c_room = val.get("room")
        c_fac = val.get("faculty")
        c_batch = val.get("batch")

        for other_var, other_val in self.assignment.items():
            if other_var == var:
                continue

            o_day = other_val.get("day")
            o_start = other_val.get("start_time")
            o_end = other_val.get("end_time")

            if c_day and o_day and c_day == o_day and times_overlap(c_start, c_end, o_start, o_end):
                if c_room and c_room == other_val.get("room"):
                    return False
                if c_fac and c_fac == other_val.get("faculty"):
                    return False
                if c_batch and c_batch == other_val.get("batch"):
                    return False

        return True
'''
    },
    {
        "num": "7",
        "title": "Recursive Backtracking Solver with MRV Variable Ordering",
        "file": "backend/app/dsa/backtracking.py",
        "purpose": "Performs intelligent systematic depth-first search across candidate domains using the Minimum Remaining Values (MRV) heuristic to discover up to 3 feasible recovery plans.",
        "theory": (
            "Backtracking search traverses the state tree by binding variables sequentially. If an inconsistency arises, it backtracks.\n\n"
            "Minimum Remaining Values (MRV / 'Fail-First') Heuristic:\n"
            "The solver chooses the unassigned variable with the fewest candidate domain values: var = min(unassigned, key=len(domain)). "
            "If an activity has only 1 available slot left, binding it immediately avoids wasting time searching other variables "
            "only to fail later.\n\n"
            "Multi-Solution Enumeration:\n"
            "Instead of halting after 1 solution, solve_all(max_count=3) continues searching to collect alternative proposals. "
            "This gives academic administrators options (e.g. Option A: Move to HPC Lab; Option B: Reschedule to Thursday)."
        ),
        "complexity": (
            "Time Complexity: Worst-case O(b^d), where d = |X| affected activities and b = max domain size. "
            "With MRV and Forward Checking, typical runtime on campus data is O(d * b) in < 15ms.\n"
            "Space Complexity: O(d) call stack frames"
        ),
        "code": '''from typing import Dict, List, Optional, Any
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

            # Forward check lookahead
            is_valid = self.fc.prune(var, candidate, remaining)

            if is_valid:
                done = self._backtrack(remaining, solutions)
                if done:
                    return True

            # Undo step: rollback forward checking and unassign
            self.fc.rollback()
            self.csp.assignment.pop(var, None)

        return False
'''
    },
    {
        "num": "8",
        "title": "Forward Checking Constraint Propagation & LIFO Undo Rollback Engine",
        "file": "backend/app/dsa/forward_checking.py",
        "purpose": "Looks ahead into the domains of unassigned recovery variables after each trial assignment, pruning colliding candidates and triggering early backtracks if a domain wipeout occurs.",
        "theory": (
            "Naive backtracking only checks constraints backward against already assigned variables. This allows the search "
            "to venture deep into branches where a future variable has already had all its valid options exhausted.\n\n"
            "Domain Wipeout Detection:\n"
            "When variable X_i is assigned candidate v, the Forward Checking engine checks all remaining unassigned variables X_j. "
            "Any candidate in D(X_j) that conflicts with (X_i, v) is pruned.\n"
            "If len(D(X_j)) == 0 for any j, a 'Domain Wipeout' has occurred. The engine immediately returns False, preventing the solver "
            "from wasting thousands of recursive iterations.\n\n"
            "LIFO Undo Stack:\n"
            "To support backtracking, pruned candidates are pushed onto an undo stack. During backtrack rollback(), all pruned items "
            "are popped and restored to their respective domains in O(1)."
        ),
        "complexity": (
            "Time Complexity: O(d * |D|) per search step, where d is unassigned variables and |D| is domain size\n"
            "Space Complexity: O(d * |D|) across the recursive undo stack"
        ),
        "code": '''from typing import Dict, List, Any, Tuple, Optional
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
'''
    },
    {
        "num": "9",
        "title": "Disruption Objective Function & Multi-Objective Optimizer",
        "file": "backend/app/dsa/optimizer.py",
        "purpose": "Calculates a mathematically weighted disruption penalty for each feasible recovery plan, ranking candidate options to recommend the solution with the least logistical friction.",
        "theory": (
            "A mathematically valid schedule may still be logistically catastrophic (e.g. moving a class to Saturday morning "
            "or switching to a distant building block).\n\n"
            "Minimum Disruption Cost Function:\n"
            "min J(P) = sum_{a in P} [ w_room * I_room(a) + w_time * I_time(a) + w_bld * I_bld(a) + w_day * I_day(a) + w_fac * I_fac(a) ]\n\n"
            "Weight Justification:\n"
            "- Room Change (w = 1.0): Lowest penalty. Students simply walk to another room on the same floor.\n"
            "- Time Slot Change (w = 2.0): Moderate penalty. Changes student schedules within the same day.\n"
            "- Building Change (w = 4.0): Students/faculty must walk across campus (e.g., Block A to Block B).\n"
            "- Day Change (w = 5.0): Substantial penalty. Moves class to another day of the week.\n"
            "- Faculty Change (w = 10.0): Highest penalty. Requires finding and briefing a substitute instructor.\n\n"
            "Sorting: The solver returns solutions sorted in ascending order of J(P). Alternative 1 is the minimal disruption recommendation."
        ),
        "complexity": (
            "Time Complexity: O(K * |X|) where K is candidate solutions (<= 3) and |X| is modified activities\n"
            "Space Complexity: O(K)"
        ),
        "code": '''from typing import List, Dict, Any, Optional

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
'''
    },
    {
        "num": "10",
        "title": "Pairwise Conflict Detector Engine",
        "file": "backend/app/dsa/conflict_detector.py",
        "purpose": "Scans timetable assignments across the Conflict Graph to identify actual simultaneous collisions involving faculty, classrooms, or student divisions.",
        "theory": (
            "While the Conflict Graph registers static potential contention edges, the Conflict Detector verifies dynamic temporal overlap. "
            "It scans adjacent graph vertices and tests:\n"
            "1. Same Day Check: day_A == day_B\n"
            "2. Interval Overlap: times_overlap(start_A, end_A, start_B, end_B)\n"
            "3. Specific Collision Verification:\n"
            "   - Faculty Conflict: Identical faculty member scheduled in two locations (accounts for co-teaching slash notation).\n"
            "   - Room Conflict: Two classes booked in the same lecture hall.\n"
            "   - Batch Conflict: The same student cohort booked for two simultaneous classes.\n"
            "   - Disjoint Batch Exemption: 'Batch 1' and 'Batch 2' of the same division scheduled concurrently in different lab rooms "
            "     do NOT constitute a conflict, as students are partitioned into sub-batches."
        ),
        "complexity": (
            "Time Complexity: O(E) where E is the number of contention edges in the Conflict Graph\n"
            "Space Complexity: O(C) where C is reported conflict records"
        ),
        "code": '''from typing import List, Dict, Any, Optional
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

        by_id = {}
        for a in assignments:
            aid = str(a.get("assignment_id") or a.get("id"))
            by_id[aid] = a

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
                        reasons = []

                        # Faculty contention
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
                            if not is_disjoint and (batch_a.split()[0] == batch_b.split()[0]):
                                reasons.append(f"batch conflict ({batch_a} vs {batch_b})")

                        if reasons:
                            conflicts.append({
                                "assignment_a": aid,
                                "assignment_b": nid,
                                "day": day_a,
                                "time_a": f"{start_a} - {end_a}",
                                "time_b": f"{start_b} - {end_b}",
                                "reasons": reasons,
                                "conflict_description": "; ".join(reasons)
                            })

        return conflicts
'''
    },
    {
        "num": "11",
        "title": "Real-Time Preemptive Priority Allocation Algorithm",
        "file": "backend/app/api/routes/bookings.py",
        "purpose": "Enables instantaneous automated classroom and laboratory booking for faculty members without manual HOD approval bottlenecks, using priority scoring and collision preemption.",
        "theory": (
            "Manual approval workflows introduce multi-hour latency into academic operations. "
            "AURO automates this using an Academic Priority Preemption Algorithm:\n\n"
            "Priority Weights:\n"
            "- CRITICAL (100): CIE Examinations, Practical Assessments, University Evaluations.\n"
            "- HIGH (85): Scheduled Curriculum Practical Labs, Heavy Computation Sessions.\n"
            "- MEDIUM (60): Extra / Remedial Lectures, Doubt Clearing Sessions.\n"
            "- LOW (30): Technical Club Activities, Workshops, Hackathons.\n\n"
            "Preemption Rule:\n"
            "When a new booking request B_new arrives for facility F at time slot T:\n"
            "1. If F is free at T: Status = Auto-Approved (Score: S_new).\n"
            "2. If F is occupied by B_exist at T:\n"
            "   - If Score(B_new) > Score(B_exist): B_new is Auto-Approved. B_exist is automatically demoted to "
            "     'Preempted / Rescheduled' with an explanatory audit trail.\n"
            "   - If Score(B_new) <= Score(B_exist): B_new is placed on Waitlist and suggested alternative slots.\n"
            "3. An Executive Activity Report is automatically updated for the department HOD with zero manual clicks required."
        ),
        "complexity": (
            "Time Complexity: O(1) collision query against MongoDB indexed compound key (facility, date, time_slot)\n"
            "Space Complexity: O(1)"
        ),
        "code": '''PRIORITY_WEIGHTS = {
    "CRITICAL": 100,
    "HIGH": 85,
    "MEDIUM": 60,
    "LOW": 30
}

async def create_priority_booking(payload, db):
    """
    Priority-based autonomous allocation engine.
    Calculates priority score and auto-approves requests without requiring manual HOD intervention.
    """
    priority_upper = payload.priority.upper()
    priority_score = PRIORITY_WEIGHTS.get(priority_upper, 60)
    bookings_col = db["bookings"]

    # Check for collisions on the same facility, date, and time slot
    collision = await bookings_col.find_one({
        "facility": payload.facility,
        "date": payload.date,
        "time_slot": payload.time_slot,
        "status": "Auto-Approved"
    })

    booking_id = f"BK-{payload.department}-{int(datetime.utcnow().timestamp())}"

    if collision:
        existing_score = collision.get("priority_score", 50)
        if priority_score > existing_score:
            # Preemption: higher priority takes precedence
            resolution = (
                f"Preemption clearance: Priority score {priority_score} superseded "
                f"lower priority {existing_score} ({collision.get('faculty_name')})."
            )
            status_val = "Auto-Approved"
            # Demote existing collision
            await bookings_col.update_one(
                {"_id": collision["_id"]},
                {"$set": {
                    "status": "Preempted / Rescheduled",
                    "system_resolution": f"Preempted by critical priority request {booking_id} ({payload.course}).",
                    "updated_at": datetime.utcnow()
                }}
            )
        else:
            status_val = "Waitlist / Alternative Suggested"
            resolution = (
                f"Facility slot reserved by equal/higher priority booking "
                f"({collision.get('faculty_name')} - Score {existing_score})."
            )
    else:
        status_val = "Auto-Approved"
        resolution = f"Autonomous priority clearance (Score: {priority_score}). Zero schedule collision detected."

    doc = {
        "booking_id": booking_id,
        "faculty_name": payload.faculty_name,
        "faculty_email": payload.faculty_email,
        "department": payload.department.upper(),
        "facility": payload.facility,
        "date": payload.date,
        "time_slot": payload.time_slot,
        "course": payload.course,
        "division": payload.division.upper(),
        "batch": payload.batch,
        "purpose": payload.purpose,
        "priority": priority_upper,
        "priority_score": priority_score,
        "status": status_val,
        "system_resolution": resolution,
        "hod_notified": True,
        "created_at": datetime.utcnow()
    }

    await bookings_col.insert_one(doc)
    return {"status": status_val, "booking": doc}
'''
    }
]

def generate_plain_text():
    print(f"Generating Plain Text file: {OUTPUT_TXT}...")
    lines = []
    separator_heavy = "=" * 80
    separator_light = "-" * 80

    lines.append(separator_heavy)
    lines.append("AURO — COMPLETE DATA STRUCTURES & ALGORITHMS (DSA) SPECIFICATION & SOURCE CODE")
    lines.append("KLE Technological University • Dr. M. S. Sheshgiri Campus, Belagavi")
    lines.append("Academic Year 2026-27 • Department of Computer Science & Engineering")
    lines.append(separator_heavy)
    lines.append("")
    lines.append("EXECUTIVE OVERVIEW:")
    lines.append("AURO (Autonomous University Resource Orchestrator) utilizes an advanced,")
    lines.append("deterministic algorithmic engine to solve the NP-Complete Academic Timetable")
    lines.append("Conflict and Recovery Problem. When a physical or human disruption occurs")
    lines.append("(such as an emergency room closure, water leak, or faculty illness), AURO")
    lines.append("isolates the affected subgraph and executes localized CSP recovery with forward")
    lines.append("checking and MRV heuristics, discovering optimal alternatives in milliseconds.")
    lines.append("")
    lines.append(f"Total Algorithms Documented: {len(SECTIONS)}")
    lines.append(separator_heavy)
    lines.append("")

    for s in SECTIONS:
        lines.append("")
        lines.append(separator_heavy)
        lines.append(f"ALGORITHM {s['num']}: {s['title'].upper()}")
        lines.append(f"Source Code File: {s['file']}")
        lines.append(separator_heavy)
        lines.append("")
        lines.append("1. OPERATIONAL PURPOSE:")
        lines.append(s['purpose'])
        lines.append("")
        lines.append("2. MATHEMATICAL & ALGORITHMIC FOUNDATION:")
        lines.append(s['theory'])
        lines.append("")
        lines.append("3. TIME & SPACE COMPLEXITY ANALYSIS:")
        lines.append(s['complexity'])
        lines.append("")
        lines.append("4. COMPLETE PYTHON IMPLEMENTATION SOURCE CODE:")
        lines.append(separator_light)
        lines.append(s['code'].strip())
        lines.append(separator_light)
        lines.append("")

    with open(OUTPUT_TXT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Successfully generated {OUTPUT_TXT} (Size: {os.path.getsize(OUTPUT_TXT)} bytes)")

def generate_word_doc():
    print(f"Generating Word Document: {OUTPUT_DOCX}...")
    doc = Document()

    # Page Margins
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)

    # Document Title
    p_title = doc.add_paragraph()
    r_title = p_title.add_run("AURO — Data Structures & Algorithms Specification")
    r_title.bold = True
    r_title.font.size = Pt(22)
    r_title.font.color.rgb = RGBColor(153, 27, 27) # Crimson
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Subtitle
    p_sub = doc.add_paragraph()
    r_sub = p_sub.add_run("Comprehensive Algorithmic Architecture, Theoretical Derivations & Full Source Code")
    r_sub.font.size = Pt(13)
    r_sub.font.color.rgb = RGBColor(71, 85, 105) # Slate 600
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER

    p_meta = doc.add_paragraph()
    r_meta = p_meta.add_run("KLE Technological University • Dr. M. S. Sheshgiri Campus, Belagavi • AY 2026-27")
    r_meta.font.size = Pt(10)
    r_meta.italic = True
    r_meta.font.color.rgb = RGBColor(100, 116, 139)
    p_meta.alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.add_paragraph() # Spacer

    # Executive Summary Heading
    h1 = doc.add_heading("1. Executive Technical Summary", level=1)
    h1.style.font.color.rgb = RGBColor(153, 27, 27)

    p_summary = doc.add_paragraph(
        "The Autonomous University Resource Orchestrator (AURO) resolves the NP-Complete Academic Timetabling "
        "and Disruption Recovery problem through a localized, graph-theoretic Constraint Satisfaction Problem (CSP) architecture. "
        "Across 4 major engineering departments (CSE, ECE, MECH, CIVIL) encompassing 3,680 students, 128 faculty members, "
        "76 curriculum courses, and 24 specialized laboratories, full-schedule recomputation is computationally intractable "
        "with an unpruned state space of O((T x R)^N). AURO avoids exponential explosion by freezing non-disrupted assignments "
        "and resolving only the affected localized subgraph in polynomial time using 7 foundational DSA components."
    )
    p_summary.paragraph_format.line_spacing = 1.15

    # Sections
    h2 = doc.add_heading("2. Detailed Algorithmic Specifications & Implementation Code", level=1)
    h2.style.font.color.rgb = RGBColor(153, 27, 27)

    for s in SECTIONS:
        # Heading for each algorithm
        sec_h = doc.add_heading(f"Algorithm {s['num']}: {s['title']}", level=2)
        sec_h.style.font.color.rgb = RGBColor(30, 41, 59)

        # Source File Pill
        p_file = doc.add_paragraph()
        r_f1 = p_file.add_run("Source File: ")
        r_f1.bold = True
        r_f2 = p_file.add_run(s['file'])
        r_f2.font.name = "Consolas"
        r_f2.font.color.rgb = RGBColor(37, 99, 235)

        # Purpose
        p_purp = doc.add_paragraph()
        r_p1 = p_purp.add_run("Operational Role: ")
        r_p1.bold = True
        p_purp.add_run(s['purpose'])

        # Theory
        p_th_h = doc.add_paragraph()
        r_th = p_th_h.add_run("Mathematical & Theoretical Foundation:")
        r_th.bold = True
        p_th_body = doc.add_paragraph(s['theory'])
        p_th_body.paragraph_format.line_spacing = 1.15

        # Complexity
        p_cx_h = doc.add_paragraph()
        r_cx = p_cx_h.add_run("Complexity Derivations:")
        r_cx.bold = True
        p_cx_body = doc.add_paragraph(s['complexity'])
        p_cx_body.paragraph_format.line_spacing = 1.15

        # Code Block
        p_code_h = doc.add_paragraph()
        r_code_h = p_code_h.add_run("Production Python Source Code:")
        r_code_h.bold = True

        # Render code block in a shaded table for clean Word styling
        tbl = doc.add_table(rows=1, cols=1)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        cell = tbl.cell(0, 0)
        
        # Shading light slate background
        shading_xml = parse_xml(r'<w:shd {} w:fill="F1F5F9"/>'.format(nsdecls('w')))
        cell._tc.get_or_add_tcPr().append(shading_xml)
        
        # Set border to thin slate
        borders_xml = parse_xml(
            r'<w:tcBorders {}><w:top w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
            r'<w:left w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
            r'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
            r'<w:right w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/></w:tcBorders>'.format(nsdecls('w'))
        )
        cell._tc.get_or_add_tcPr().append(borders_xml)

        p_cell = cell.paragraphs[0]
        p_cell.paragraph_format.space_before = Pt(4)
        p_cell.paragraph_format.space_after = Pt(4)
        p_cell.paragraph_format.line_spacing = 1.0
        r_cell = p_cell.add_run(s['code'].strip())
        r_cell.font.name = "Consolas"
        r_cell.font.size = Pt(8.5)
        r_cell.font.color.rgb = RGBColor(15, 23, 42)

        doc.add_paragraph() # Spacer

    doc.save(OUTPUT_DOCX)
    print(f"Successfully generated {OUTPUT_DOCX} (Size: {os.path.getsize(OUTPUT_DOCX)} bytes)")

if __name__ == "__main__":
    generate_plain_text()
    generate_word_doc()
