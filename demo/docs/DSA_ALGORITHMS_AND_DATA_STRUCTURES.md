# AURO — Comprehensive Data Structures & Algorithms (DSA) Architecture Specification
### KLE Technological University • Dr. M. S. Sheshgiri Campus, Belagavi
**Academic Year 2026–27 • Department of Computer Science & Engineering**

---

## 1. Executive Summary

The **Autonomous University Resource Orchestrator (AURO)** is built upon a deterministic, high-performance Data Structures and Algorithms (DSA) core. In a large academic institution comprising 4 major engineering departments (CSE, ECE, MECH, CIVIL), 3,680 students, 128 faculty members, 76 active curriculum courses, 48 classrooms, and 24 specialized laboratories across 4 campus blocks, academic scheduling is an **NP-Complete Constraint Satisfaction Problem (CSP)**.

Brute-force scheduling over $N$ activities across $T$ time slots and $R$ facilities has a worst-case state space of $\mathcal{O}((T \times R)^N)$, which quickly exceeds $10^{150}$ possible configurations. AURO avoids full-schedule recomputation by adopting a **Localized Disruption Recovery Architecture**. When an outage or conflict occurs (e.g., room closure, faculty emergency, or CIE exam preemption), AURO isolates only the affected subgraph and resolves it in polynomial time using 7 foundational DSA components:

```mermaid
flowchart TD
    A["Resource Outage / Booking Request"] --> B["Hash Maps Index Lookups: O(1)"]
    B --> C["Conflict Graph: Undirected G(V, E)"]
    C --> D["BFS Impact Analyzer: Ripple Traversal O(V+E)"]
    D --> E["Min-Heap Priority Queue: Urgency Sorting O(log N)"]
    E --> F["Localized CSP Formulation"]
    F --> G["Backtracking Solver with MRV Heuristic"]
    G <--> H["Forward Checking Engine: Lookahead Pruning"]
    G --> I["Disruption Optimizer: Multi-Objective Scoring"]
    I --> J["Constraint Validator: Hard Rule Verification"]
    J --> K["Autonomous Allocation / Recovery Plan"]
```

---

## 2. The 7 Core Data Structures & Algorithms

AURO implements 7 primary DSA primitives residing in [`demo/backend/app/dsa/`](file:///d:/mini%20project/demo/backend/app/dsa/):

---

### Component 1: Conflict Graph (`ConflictGraph`)
- **File Reference**: [`app/dsa/graph.py`](file:///d:/mini%20project/demo/backend/app/dsa/graph.py)
- **Primary Data Structure**: Undirected Graph $G = (V, E)$ implemented via **Adjacency Lists** (`Dict[str, Set[str]]`) coupled with an **Edge Metadata Hash Map** (`Dict[Tuple[str, str], Dict[str, Any]]`).

#### Mathematical Definition
- **Vertices ($V$)**: Every scheduled academic activity (lecture, tutorial, laboratory session).
  $$V = \{ a_1, a_2, \dots, a_n \}$$
- **Edges ($E$)**: An undirected edge exists between $a_i$ and $a_j$ ($i \neq j$) if and only if they contend for one or more identical physical or human resources:
  $$(a_i, a_j) \in E \iff \text{Faculty}(a_i) \cap \text{Faculty}(a_j) \neq \emptyset \;\lor\; \text{Room}(a_i) = \text{Room}(a_j) \;\lor\; \text{Batch}(a_i) = \text{Batch}(a_j)$$

#### Half-Open Time Overlap Comparison
AURO evaluates temporal collisions using half-open continuous intervals $[t_{\text{start}}, t_{\text{end}})$:
$$\text{Overlap}(A, B) \iff (t_{\text{start}}^A < t_{\text{end}}^B) \;\land\; (t_{\text{start}}^B < t_{\text{end}}^A)$$
*Edge Case Handled*: A morning lecture ending at `10:00 AM` does **not** conflict with a mid-morning lecture starting at `10:00 AM`.

#### Complexity Analysis
| Operation | Brute-Force | AURO Hash-Indexed Graph |
|---|---|---|
| Graph Construction | $\mathcal{O}(V^2)$ | $\mathcal{O}(V + E)$ via inverted index grouping |
| Edge Verification (`are_adjacent`) | $\mathcal{O}(V)$ | $\mathcal{O}(1)$ average |
| Neighborhood Traversal (`get_neighbors`) | $\mathcal{O}(V)$ | $\mathcal{O}(\deg(v))$ |
| Vertex / Edge Deletion | $\mathcal{O}(V^2)$ | $\mathcal{O}(\deg(v))$ |
| Space Complexity | $\mathcal{O}(V^2)$ matrix | $\mathcal{O}(V + E)$ Adjacency List |

---

### Component 2: Breadth-First Search Impact Analyzer (`BFSImpactAnalyzer`)
- **File Reference**: [`app/dsa/bfs_impact.py`](file:///d:/mini%20project/demo/backend/app/dsa/bfs_impact.py)
- **Primary Algorithm**: Level-order Breadth-First Search (BFS) using a double-ended queue (`collections.deque`) and a hash-set visited registry (`Set[str]`).

#### Algorithm Mechanics
When a resource disruption occurs (e.g., *Data Science & AI Lab A-2* flooded or closed for maintenance), the ripple effect on faculty, students, and adjacent schedules is traced layer by layer:
1. **Level 0**: Directly canceled activity (the root node).
2. **Level 1**: Immediate resource contention neighbors (same lab room or same instructor on that day).
3. **Level 2**: Secondary cascades (e.g., student batch cannot attend displaced class due to a subsequent elective lecture).
4. **Multi-Source BFS**: For full-day facility outages, all activities scheduled in that facility are enqueued simultaneously at Level 0.

#### Pseudocode
```python
def find_impacted(graph, start_id, max_depth=None):
    visited = {start_id}
    queue = deque([(start_id, 0)])
    impacted = []
    
    while queue:
        current_id, depth = queue.popleft()
        impacted.append((current_id, depth))
        
        if max_depth is not None and depth >= max_depth:
            continue
            
        for neighbor in sorted(graph.get_neighbors(current_id)):
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append((neighbor, depth + 1))
                
    return impacted
```

#### Complexity Analysis
- **Time Complexity**: $\mathcal{O}(V + E)$ where $V$ is the number of timetable sessions and $E$ is the number of resource contention edges.
- **Space Complexity**: $\mathcal{O}(V)$ for the visited set and the FIFO queue.

---

### Component 3: Min-Heap Priority Queue (`PriorityQueue`)
- **File Reference**: [`app/dsa/priority_queue.py`](file:///d:/mini%20project/demo/backend/app/dsa/priority_queue.py)
- **Primary Data Structure**: Binary Min-Heap (`heapq`) with stable sequential FIFO tie-breaking.

#### Priority Tiers
$$\text{Priority Levels} = \{ \text{EMERGENCY: } 0, \text{HIGH: } 1, \text{NORMAL: } 2, \text{LOW: } 3 \}$$

| Priority Level | Numeric Value | Academic Context | Preemption Precedence |
|---|---|---|---|
| **EMERGENCY** | `0` | Sudden lab fire/hardware failure, exam hall collapse | Preempts all activities |
| **HIGH** | `1` | University evaluation, CIE quiz, end-sem practical lab | Preempts Normal & Low |
| **NORMAL** | `2` | Regular curriculum theory session, scheduled lab | Standard scheduling |
| **LOW** | `3` | Student club activity, remedial review, seminar | Yields to higher weights |

#### Stable Tie-Breaking Formula
To prevent unstable object comparisons in Python's heap when two tasks share the same priority level, tuples are stored as:
$$\text{Heap Entry} = (\text{PriorityLevel}, \text{Counter}_{\text{FIFO}}, \text{TaskPayload})$$
- When `PriorityLevel` matches, the monotonically increasing `Counter` ensures strict First-In, First-Out (FIFO) resolution.

#### Complexity Analysis
- **Insert (`push`)**: $\mathcal{O}(\log N)$
- **Extract Minimum (`pop`)**: $\mathcal{O}(\log N)$
- **Inspect Root (`peek`)**: $\mathcal{O}(1)$
- **Space Complexity**: $\mathcal{O}(N)$

---

### Component 4: In-Memory Inverted Index Hash Maps (`HashMaps`)
- **File Reference**: [`app/dsa/hash_maps.py`](file:///d:/mini%20project/demo/backend/app/dsa/hash_maps.py)
- **Primary Data Structure**: Dual-level Hash Maps and Inverted Index Buckets:
  - `Dict[str, Dict[str, Any]]` (Entity Maps: Rooms, Faculty, Batches, Assignments)
  - `Dict[str, Dict[str, List[str]]]` (Inverted Index Tables)

#### Inverted Index Architecture
Rather than iterating over thousands of assignment rows to verify if a faculty member or classroom is free, AURO maintains 4 inverted index tables:
1. `assignments_by_room`: $\text{Room ID} \to [a_1, a_4, a_{19}, \dots]$
2. `assignments_by_faculty`: $\text{Faculty Name} \to [a_2, a_7, a_{12}, \dots]$
3. `assignments_by_batch`: $\text{Cohort Key (e.g. CSE-Y3-DivA)} \to [a_1, a_3, a_5, \dots]$
4. `assignments_by_day`: $\text{Day (e.g. Mon, Wed)} \to [a_1, a_2, \dots]$

#### Complexity Analysis
- **Entity Lookup**: $\mathcal{O}(1)$ average-time retrieval.
- **Index Addition**: $\mathcal{O}(1)$ amortized.
- **Inverted Query**: $\mathcal{O}(k)$ where $k$ is the number of assignments booked for that specific entity on that day.

---

### Component 5: Localized Constraint Satisfaction Problem (`LocalizedCSP`)
- **File Reference**: [`app/dsa/csp.py`](file:///d:/mini%20project/demo/backend/app/dsa/csp.py)
- **Mathematical Model**: Formalized CSP triplet $\langle X, D, C \rangle$.

#### Triple Formulation
1. **Variables ($X$)**: The subset of disrupted activities:
   $$X = \{ a_k \mid a_k \text{ affected by disruption} \}, \quad |X| \ll |V|$$
2. **Domains ($D$)**: Feasible candidate assignment tuples:
   $$D(a_k) = \left\{ (\text{slot}, \text{room}) \in \mathcal{S} \times \mathcal{R} \;\middle|\; \text{Valid}(a_k, \text{slot}, \text{room}) \right\}$$
   *Domain Filtering Rules*:
   - Duration match: $\text{Duration}(\text{slot}) = \text{Duration}(a_k)$
   - Capacity constraint: $\text{Capacity}(\text{room}) \ge \text{BatchSize}(a_k)$
   - Equipment check: If $a_k$ is a laboratory session, $\text{room}$ must be a designated laboratory.
3. **Constraints ($C$)**:
   - **Hard Temporal Exclusivity**: No room, faculty member, or student division may be assigned to two overlapping intervals on the same day.
   - **Fixed Assignment Invariance**: Candidates must not conflict with any already scheduled, undisturbed timetable session.

#### Complexity Analysis
- By circumscribing the problem to $|X|$ disrupted activities instead of all $N$ university sessions, the state space reduces from $(T \times R)^N$ to $(T \times R)^{|X|}$, typically where $|X| \le 5$, rendering it solvable in milliseconds.

---

### Component 6: Recursive Backtracking Solver with MRV Heuristic (`BacktrackingSolver`)
- **File Reference**: [`app/dsa/backtracking.py`](file:///d:/mini%20project/demo/backend/app/dsa/backtracking.py)
- **Primary Algorithm**: Depth-First Search (DFS) with recursive backtracking and **Minimum Remaining Values (MRV)** heuristic ordering.

#### MRV ("Fail-First") Variable Ordering
Instead of selecting variables arbitrarily, AURO picks the variable with the smallest remaining candidate domain:
$$x^* = \arg\min_{x \in \text{Unassigned}} |D(x)|$$
- **Rationale**: If an activity has only 1 or 2 valid slots left due to tight laboratory or room availability, testing it first either finds a solution quickly or triggers early failure before exploring irrelevant deep paths.

#### Multi-Alternative Solution Generation
Rather than stopping at the first viable configuration, AURO's solver collects up to $k = 3$ distinct feasible schedules so administrators or HODs can choose between minimal-disruption alternatives.

#### Complexity Analysis
- **Worst-Case**: $\mathcal{O}(b^d)$ where $b = \max |D(x)|$ and $d = |X|$.
- **Average-Case with MRV & Pruning**: $\mathcal{O}(d \cdot b)$, terminating nearly instantaneously on campus data graphs.

---

### Component 7: Forward Checking Lookahead Engine (`ForwardCheckingEngine`)
- **File Reference**: [`app/dsa/forward_checking.py`](file:///d:/mini%20project/demo/backend/app/dsa/forward_checking.py)
- **Primary Algorithm**: Constraint Propagation with Domain Pruning and LIFO Rollback Undo Stack.

#### Mechanism & Domain Wipeout
When variable $x_i$ is assigned value $v = (\text{slot}, \text{room})$:
1. For every remaining unassigned variable $x_j$, scan its domain $D(x_j)$.
2. If any candidate $u \in D(x_j)$ conflicts with $(x_i, v)$ (shares room, faculty, or cohort at overlapping times), prune $u$ from $D(x_j)$.
3. **Domain Wipeout Failure Check**:
   $$\exists x_j \in \text{Unassigned} \text{ such that } |D(x_j)| = 0 \implies \text{Immediate Backtrack}$$
4. **LIFO Undo Stack**: All pruned candidates are pushed onto an undo stack (`self.undo_stack: List[List[Tuple[str, Dict]]]`). When backtracking occurs, the exact pruned values are restored in $\mathcal{O}(1)$ without re-evaluating the graph.

---

## 3. Disruption Optimizer & Multi-Objective Objective Function

- **File Reference**: [`app/dsa/optimizer.py`](file:///d:/mini%20project/demo/backend/app/dsa/optimizer.py)

When multiple mathematically valid recovery alternatives are discovered by the Backtracking Solver, AURO evaluates and ranks them using a **Minimum Disruption Cost Function**:

$$\min \mathcal{J}(\mathcal{P}) = \sum_{a \in \mathcal{P}} \left( w_r \cdot \mathbb{I}_{\text{room}}(a) + w_t \cdot \mathbb{I}_{\text{time}}(a) + w_d \cdot \mathbb{I}_{\text{day}}(a) + w_b \cdot \mathbb{I}_{\text{bld}}(a) + w_f \cdot \mathbb{I}_{\text{fac}}(a) \right)$$

### Cost Penalty Weights

| Penalty Factor | Variable | Weight ($w$) | Rationale |
|---|---|---|---|
| **Room Change** | $\mathbb{I}_{\text{room}}$ | `1.0` | Minor inconvenience: students walk to an adjacent classroom in the same block. |
| **Time Slot Change** | $\mathbb{I}_{\text{time}}$ | `2.0` | Shifts class timing on the same day (e.g. 08:00 AM to 11:30 AM). |
| **Building Block Change** | $\mathbb{I}_{\text{bld}}$ | `4.0` | Requires students/faculty to move between campus blocks (Block A to Block B). |
| **Day Change** | $\mathbb{I}_{\text{day}}$ | `5.0` | Moves session to a different day of the week, altering weekly academic rhythm. |
| **Faculty Substitution** | $\mathbb{I}_{\text{fac}}$ | `10.0` | High academic impact: requires a substitute instructor. |

The candidate plan with the **lowest total disruption score** is presented as **Alternative 1 (Recommended)**.

---

## 4. Priority-Based Automated Booking Engine

- **File Reference**: [`app/api/routes/bookings.py`](file:///d:/mini%20project/demo/backend/app/api/routes/bookings.py) & [`FacultyBookingPage.tsx`](file:///d:/mini%20project/demo/frontend/src/pages/FacultyBookingPage.tsx)

AURO eliminates administrative bottlenecks by replacing manual HOD click approvals with a **Weighted Priority Auto-Allocation Engine**:

$$\text{Priority Weights}: \quad \mathcal{W}_{\text{CRITICAL}} = 100, \quad \mathcal{W}_{\text{HIGH}} = 85, \quad \mathcal{W}_{\text{MEDIUM}} = 60, \quad \mathcal{W}_{\text{LOW}} = 30$$

```mermaid
flowchart TD
    Req["Faculty Booking Request: Facility, Date, Time, Priority Score"] --> Check{"Collision on Facility + Slot?"}
    Check -- "No Collision" --> AutoApp["Status: Auto-Approved (Score: S)\nConflict Rate: 0.0%"]
    Check -- "Collision Detected" --> Comp{"Is New Priority > Existing Booking Priority?"}
    Comp -- "Yes (Preemption)" --> Preempt["1. New Request Auto-Approved\n2. Existing Booking demoted to Rescheduled\n3. HOD Notified via Executive Audit"]
    Comp -- "No" --> Waitlist["Status: Waitlist / Suggest Alternative Slot\nExisting Reservation Maintained"]
    AutoApp --> Report["Dispatched to HOD Executive Activity Report"]
    Preempt --> Report
    Waitlist --> Report
```

### Preemption Collision Matrix
1. **Collision Check**:
   $$\text{Collision} \iff (\text{Facility}_{\text{req}} = \text{Facility}_{\text{exist}}) \;\land\; (\text{Date}_{\text{req}} = \text{Date}_{\text{exist}}) \;\land\; \text{Overlap}(\text{Time}_{\text{req}}, \text{Time}_{\text{exist}})$$
2. **Preemption Resolution**:
   - If $\mathcal{W}_{\text{new}} > \mathcal{W}_{\text{exist}}$: The new request is **Auto-Approved**; the existing booking is assigned `Preempted / Rescheduled` status.
   - If $\mathcal{W}_{\text{new}} \le \mathcal{W}_{\text{exist}}$: The existing booking is protected; the new request is flagged with alternative slot recommendations.
3. **Zero Bottleneck Governance**: The Head of Department receives a live activity feed and executive report with 0.0% conflict rate.

---

## 5. Summary Table: Time & Space Complexity

| DSA Component | File | Primary Data Structure / Algorithm | Time Complexity (Average) | Time Complexity (Worst-Case) | Space Complexity |
|---|---|---|---|---|---|
| **Conflict Graph** | `graph.py` | Adjacency List + Edge Metadata Map | $\mathcal{O}(V + E)$ | $\mathcal{O}(V + E)$ | $\mathcal{O}(V + E)$ |
| **Half-Open Intervals** | `graph.py` | Relational interval comparison | $\mathcal{O}(1)$ | $\mathcal{O}(1)$ | $\mathcal{O}(1)$ |
| **BFS Impact Analyzer** | `bfs_impact.py` | Level-Order Queue Traversal | $\mathcal{O}(V + E)$ | $\mathcal{O}(V + E)$ | $\mathcal{O}(V)$ |
| **Multi-Source BFS** | `bfs_impact.py` | Multi-Root Deque Traversal | $\mathcal{O}(V + E)$ | $\mathcal{O}(V + E)$ | $\mathcal{O}(V)$ |
| **Priority Queue** | `priority_queue.py` | Binary Min-Heap with FIFO Tie-Breaking | $\mathcal{O}(\log N)$ push/pop | $\mathcal{O}(\log N)$ | $\mathcal{O}(N)$ |
| **Inverted Hash Maps** | `hash_maps.py` | Inverted Index Bucketing | $\mathcal{O}(1)$ lookup | $\mathcal{O}(k)$ bucket scan | $\mathcal{O}(N)$ |
| **Localized CSP** | `csp.py` | Variable-Domain-Constraint Triplet | $\mathcal{O}(\|X\| \cdot \|S\| \cdot \|R\|)$ | $\mathcal{O}(\|X\| \cdot \|S\| \cdot \|R\|)$ | $\mathcal{O}(\|X\| \cdot \|D\|)$ |
| **Backtracking Solver** | `backtracking.py` | Recursive DFS with MRV Ordering | $\mathcal{O}(d \cdot b)$ with pruning | $\mathcal{O}(b^d)$ | $\mathcal{O}(d)$ call stack |
| **Forward Checking** | `forward_checking.py` | Constraint propagation & LIFO rollback | $\mathcal{O}(d \cdot \|D\|)$ | $\mathcal{O}(d \cdot \|D\|)$ | $\mathcal{O}(d \cdot \|D\|)$ stack |
| **Disruption Optimizer** | `optimizer.py` | Weighted penalty objective function | $\mathcal{O}(K \cdot \|X\|)$ | $\mathcal{O}(K \cdot \|X\|)$ | $\mathcal{O}(K)$ |
| **Conflict Detector** | `conflict_detector.py` | Pairwise interval & resource scanner | $\mathcal{O}(E)$ | $\mathcal{O}(E)$ | $\mathcal{O}(E)$ |

---

## 6. End-to-End Execution Trace

### Scenario: Sudden Outage in Data Science & AI Lab (A-2) on Friday

1. **Detection**:
   - Outage reported: `room_id = "A-2"`, `day = "Friday"`, `window = "01:30 - 05:30"`.
2. **Identification via HashMaps**:
   - `HashMaps.index_get("assignments_by_room", "A-2")` instantly fetches the affected sessions in $\mathcal{O}(1)$ time:
     - Session 1: `26ECSP309 - Deep Learning Lab (CSE Sem 5 - Div A, Batch 1)`
     - Session 2: `26ECSE346 - AI Assisted Software Dev Lab (CSE Sem 5 - Div C, Batch 2)`
3. **Ripple-Effect Analysis via BFS**:
   - `BFSImpactAnalyzer` traverses neighboring edges in `ConflictGraph`.
   - Level 1 discovers that instructor *Dr. Salma Shahapur* is also scheduled for a theory session at 03:30 PM.
4. **Task Prioritization via PriorityQueue**:
   - Lab practical assessments are categorized as `PriorityLevel.HIGH (1)` and enqueued before regular theory queries.
5. **CSP Formulation**:
   - Variables: $\{A_1, A_2\}$.
   - Domains: Filter available rooms on Friday matching lab capabilities (e.g. *Systems Programming Lab A-1*, *HPC Lab A-6*).
6. **Backtracking Search with Forward Checking**:
   - MRV picks $A_1$ (fewest available GPU lab slots).
   - Assigns $A_1 \to (\text{Friday 01:30 - 03:30}, \text{HPC Lab A-6})$.
   - Forward checking prunes *HPC Lab A-6* for Friday 01:30–03:30 from the domain of $A_2$.
   - Assigns $A_2 \to (\text{Friday 03:30 - 05:30}, \text{HPC Lab A-6})$.
7. **Disruption Optimization & Verification**:
   - `Optimizer` computes disruption score:
     $$\mathcal{J} = 1.0 \times \text{room\_change} + 0 \times \text{day\_change} + 0 \times \text{time\_change} = 1.0 \quad (\text{Minimal Impact})$$
   - `ConstraintValidator` verifies 0 hard constraint collisions.
8. **Deployment & Notification**:
   - Timetable updated; notifications automatically dispatched to affected students in Div A and Div C.
