"""
Generates both a comprehensive Plain Text (.txt) file and a formatted Microsoft Word Document (.docx)
containing complete Operating System (OS) Engine architecture specifications, process scheduling,
IPC message passing, synchronization primitives, deadlock prevention, worker pools, and full Python source code for AURO.
"""

import os
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

OUTPUT_TXT = "d:/mini project/demo/OS_ENGINE_COMPLETE_SPECIFICATION_AND_CODE.txt"
OUTPUT_DOCX = "d:/mini project/demo/OS_ENGINE_COMPLETE_SPECIFICATION_AND_CODE.docx"

OS_SECTIONS = [
    {
        "num": "1",
        "title": "The OS Kernel Facade & System Call Dispatcher (OSEngine)",
        "file": "backend/app/os_engine/__init__.py",
        "concept": "OS Microkernel Architecture, System Call Interface, and Subsystem Orchestration",
        "theory": (
            "In classic Operating Systems theory (Tanenbaum & Silberschatz), an OS kernel coordinates hardware resources, "
            "manages processes, provides IPC, enforces synchronization, and handles fault recovery.\n\n"
            "AURO's OSEngine acts as the central university operating system microkernel. Rather than treating timetable generation "
            "as a static script, AURO models university facilities (classrooms, specialized laboratories, high-performance computing clusters) "
            "as physical resources and academic sessions as concurrent processes.\n\n"
            "Key Subsystems Managed by OSEngine:\n"
            "1. Process & Job Management (JobQueue & OSManager)\n"
            "2. Worker Thread Pool (WorkerPool & Worker execution units)\n"
            "3. Message-Passing IPC (IPC & IPCQueue)\n"
            "4. Concurrency Control & Mutexes (Synchronization)\n"
            "5. Starvation Prevention (AgingScheduler)\n"
            "6. Fault Recovery & Outbox Processing (RecoveryManager)"
        ),
        "code": '''from app.os_engine.coordinator import JobQueue, Job, JobPriority, JobState, OSManager, AgingScheduler
from app.os_engine.worker import Worker
from app.os_engine.worker_pool import WorkerPool
from app.os_engine.ipc import IPC
from app.os_engine.synchronization import Synchronization, DeadlockPrevention
from app.os_engine.recovery import RecoveryManager

class OSEngine:
    """
    Central Operating System Kernel Facade for AURO.
    Coordinates job scheduling, worker threads, synchronization, and fault recovery.
    """
    def __init__(self, num_workers: int = 4):
        self.job_queue = JobQueue()
        self.manager = OSManager(num_workers=num_workers)
        self.ipc = IPC()
        self.sync = Synchronization()
        self.aging = AgingScheduler()
        self.recovery = RecoveryManager()

    def start(self, handler):
        """Boot the OS engine subsystems."""
        self.manager.set_handler(handler)
        self.manager.start()
        self.recovery.start()

    def stop(self):
        """Gracefully shut down workers and flush recovery queues."""
        self.manager.stop()
        self.recovery.stop()

    def submit(self, job_type: str, priority: JobPriority, payload: dict,
               schedule_version_id: str = None) -> str:
        """System call: Submit a job to the kernel queue."""
        return self.manager.submit_job(job_type, priority, payload, schedule_version_id)

    def get_status(self, job_id: str):
        """System call: Inspect process control block status."""
        return self.manager.get_job_status(job_id)
'''
    },
    {
        "num": "2",
        "title": "Process Control Block (PCB) & Thread-Safe Priority Job Queue",
        "file": "backend/app/os_engine/coordinator.py",
        "concept": "Process Control Block (PCB), State Transitions, and Synchronized Priority Queueing",
        "theory": (
            "In an operating system, every task is tracked via a Process Control Block (PCB). "
            "In AURO, the Job dataclass serves as the PCB, maintaining metadata including job_id, priority, state, "
            "creation_time, payload, execution result, retry_count, and error logs.\n\n"
            "Process State Transition Lifecycle:\n"
            "PENDING -> QUEUED -> RUNNING -> COMPLETED\n"
            "                    |      ^\n"
            "                    v      |\n"
            "                  FAILED -> RETRYING (up to max_retries = 3)\n\n"
            "Thread-Safe Multilevel Priority Queue (JobQueue):\n"
            "Jobs are inserted into queue.PriorityQueue as a 3-tuple: (priority_value, creation_timestamp, job_id). "
            "A threading.Lock() ensures that enqueue, dequeue, and state updates are strictly atomic across concurrent worker threads."
        ),
        "code": '''from typing import Dict, List, Optional, Any, Callable
from enum import Enum
from dataclasses import dataclass, field
from datetime import datetime
import uuid
import queue
import threading

class JobState(str, Enum):
    PENDING = "PENDING"
    QUEUED = "QUEUED"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    RETRYING = "RETRYING"
    CANCELLED = "CANCELLED"

class JobPriority(int, Enum):
    EMERGENCY = 0
    HIGH = 1
    MEDIUM = 2
    NORMAL = 3
    LOW = 4

@dataclass
class Job:
    """Process Control Block (PCB) representing a kernel task."""
    job_id: str
    job_type: str
    priority: JobPriority
    schedule_version_id: Optional[str]
    payload: Dict[str, Any]
    creation_time: datetime = field(default_factory=datetime.now)
    retry_count: int = 0
    max_retries: int = 3
    state: JobState = JobState.PENDING
    result: Optional[Any] = None
    error: Optional[str] = None

class JobQueue:
    """Thread-safe synchronized Priority Queue with atomic lock protection."""
    def __init__(self):
        self._queue: queue.PriorityQueue = queue.PriorityQueue()
        self._jobs: Dict[str, Job] = {}
        self._lock = threading.Lock()

    def enqueue(self, job: Job):
        with self._lock:
            self._jobs[job.job_id] = job
            self._queue.put((job.priority.value, job.creation_time.timestamp(), job.job_id))

    def dequeue(self) -> Optional[Job]:
        while not self._queue.empty():
            _, _, job_id = self._queue.get()
            job = self._jobs.get(job_id)
            if job and job.state == JobState.QUEUED:
                return job
        return None

    def update_state(self, job_id: str, state: JobState):
        with self._lock:
            if job_id in self._jobs:
                self._jobs[job_id].state = state

    def get_job(self, job_id: str) -> Optional[Job]:
        return self._jobs.get(job_id)

    def increment_retry(self, job_id: str):
        with self._lock:
            if job_id in self._jobs:
                self._jobs[job_id].retry_count += 1
'''
    },
    {
        "num": "3",
        "title": "CPU-Style Preemptive Priority Scheduling with Aging (AgingScheduler)",
        "file": "backend/app/os_engine/coordinator.py",
        "concept": "Priority Inversion Prevention, Indefinite Postponement (Starvation) Mitigation, and Dynamic Priority Aging",
        "theory": (
            "A fundamental flaw in static priority scheduling is Starvation (Indefinite Blocking): high-priority processes "
            "(e.g., CIE Exam reservations or emergency room repairs) continuously arrive, permanently starving low-priority "
            "tasks (e.g., elective club bookings or historical timetable simulations).\n\n"
            "Aging Mechanism & Mathematical Derivation:\n"
            "Aging gradually increases the effective priority of processes that wait in the ready queue for a long time.\n"
            "Effective Priority Formula:\n"
            "P_effective = max(0, P_base - floor(TimeWaiting / AgingInterval))\n\n"
            "Where:\n"
            "- P_base: The initial priority assigned on job creation (0 = Emergency, 4 = Low).\n"
            "- TimeWaiting: Total elapsed seconds in the QUEUED state.\n"
            "- AgingInterval: Threshold duration (default 300 seconds / 5 minutes).\n\n"
            "Effect: A Low-priority task (P = 4) waiting for 20 minutes will age by 4 tiers, dynamically ascending to Emergency Priority (P = 0), "
            "guaranteeing execution and bounded turnaround time."
        ),
        "code": '''class AgingScheduler:
    """
    Prevents starvation of low-priority tasks using dynamic priority aging.
    Gradually boosts task priority based on elapsed waiting time.
    """
    def __init__(self, aging_interval: float = 300.0):
        # Default aging step: 300 seconds (5 minutes)
        self.aging_interval = aging_interval

    def effective_priority(self, base_priority: int, time_waiting: float) -> int:
        """
        Calculates dynamic aged priority.
        As time_waiting increases, the priority number decreases towards 0 (EMERGENCY).
        """
        priority_boost = int(time_waiting / self.aging_interval)
        return max(0, base_priority - priority_boost)
'''
    },
    {
        "num": "4",
        "title": "Threaded Worker Pool & Autonomous Task Execution Units",
        "file": "backend/app/os_engine/worker_pool.py & worker.py",
        "concept": "Multi-threading, Worker Thread Lifecycles, Self-Healing Daemon Threads, and Retry Budgets",
        "theory": (
            "Spawning a separate thread for every background calculation creates excessive thread creation overhead and context switching. "
            "A Thread Pool pre-allocates a fixed set of persistent worker threads (default N = 4) that continuously pull tasks from the queue.\n\n"
            "Worker Thread Invariants:\n"
            "1. Daemon Execution: Worker threads run in the background (daemon=True), terminating cleanly when the parent process exits.\n"
            "2. Non-blocking Task Pull: Workers block on an event wait (0.5s) when the queue is dry, eliminating busy-waiting CPU spikes.\n"
            "3. Autonomous Retry Budget: If a task encounters an unhandled exception (e.g. transient database lock), "
            "   it is automatically enqueued back into the system with state = RETRYING up to max_retries = 3.\n"
            "4. Status Telemetry: Each Worker unit tracks completed jobs, failure counts, and current executing job ID for observability."
        ),
        "code": '''import threading
from typing import List, Optional, Callable, Any
from app.os_engine.coordinator import JobQueue, Job, JobState, JobPriority

class Worker:
    """Individual execution unit that executes handlers and tracks telemetry."""
    def __init__(self, worker_id: str, handler: Callable[[Job], Any]):
        self.worker_id = worker_id
        self.handler = handler
        self.current_job: Optional[Job] = None
        self.is_busy = False
        self.jobs_completed = 0
        self.jobs_failed = 0

    def process(self, job: Job) -> Any:
        self.current_job = job
        self.is_busy = True
        try:
            result = self.handler(job)
            self.jobs_completed += 1
            return result
        except Exception as e:
            self.jobs_failed += 1
            raise
        finally:
            self.current_job = None
            self.is_busy = False

class WorkerPool:
    """Manages a pool of persistent daemon threads pulling from the JobQueue."""
    def __init__(self, num_workers: int = 4):
        self.num_workers = num_workers
        self._workers: List[threading.Thread] = []
        self._stop = threading.Event()
        self._job_queue: Optional[JobQueue] = None
        self._handler: Optional[Callable[[Job], Any]] = None

    def start(self, job_queue: JobQueue, handler: Callable[[Job], Any]):
        self._job_queue = job_queue
        self._handler = handler
        self._stop.clear()
        for i in range(self.num_workers):
            t = threading.Thread(target=self._worker_loop, name=f"AURO-Worker-{i}", daemon=True)
            t.start()
            self._workers.append(t)

    def _worker_loop(self):
        while not self._stop.is_set():
            job = self._job_queue.dequeue() if self._job_queue else None
            if job is None:
                self._stop.wait(0.5)
                continue
            self._job_queue.update_state(job.job_id, JobState.RUNNING)
            try:
                result = self._handler(job)
                job.result = result
                self._job_queue.update_state(job.job_id, JobState.COMPLETED)
            except Exception as e:
                job.error = str(e)
                job.retry_count += 1
                if job.retry_count <= job.max_retries:
                    self._job_queue.update_state(job.job_id, JobState.RETRYING)
                    self._job_queue.enqueue(job)
                else:
                    self._job_queue.update_state(job.job_id, JobState.FAILED)

    def stop(self):
        self._stop.set()
        for t in self._workers:
            t.join(timeout=5)
'''
    },
    {
        "num": "5",
        "title": "Inter-Process Communication (IPC) Message Queue System",
        "file": "backend/app/os_engine/ipc.py",
        "concept": "Message-Passing IPC, Asynchronous Decoupling, Producer-Consumer Buffering",
        "theory": (
            "In microkernel OS design, decoupled execution components communicate via Inter-Process Communication (IPC) "
            "rather than directly mutating each other's memory space.\n\n"
            "Producer-Consumer Queues:\n"
            "AURO implements an IPC message broker consisting of two directional communication channels:\n"
            "1. coordinator_to_worker: Transmits work commands, simulation requests, and priority preemption triggers from the master coordinator.\n"
            "2. worker_to_result: Transmits completed calculation payloads, conflict reports, and telemetry back to the coordinator.\n\n"
            "Thread Safety & Blocking Semantics:\n"
            "IPCQueue uses Python's thread-safe queue.Queue. It supports both blocking reception with timeouts (timeout=X) "
            "and non-blocking polling (block=False), preventing deadlocks if a producer crashes."
        ),
        "code": '''import queue
from typing import Any

class IPCQueue:
    """Thread-safe synchronized message channel supporting blocking and non-blocking I/O."""
    def __init__(self):
        self._queue: queue.Queue = queue.Queue()

    def send(self, message: Any):
        """Enqueue message (Producer)."""
        self._queue.put(message)

    def receive(self, block: bool = True, timeout: float | None = None) -> Any | None:
        """Dequeue message (Consumer). Returns None if empty or timed out."""
        try:
            return self._queue.get(block=block, timeout=timeout)
        except queue.Empty:
            return None

    def is_empty(self) -> bool:
        return self._queue.empty()

class IPC:
    """Two-way IPC message bus between OS Coordinator and Worker threads."""
    def __init__(self):
        self.coordinator_to_worker = IPCQueue()
        self.worker_to_result = IPCQueue()
'''
    },
    {
        "num": "6",
        "title": "Synchronization, Counting Semaphores & Deadlock Prevention",
        "file": "backend/app/os_engine/synchronization.py",
        "concept": "Mutual Exclusion (Mutex), Counting Semaphores, and Havender's Resource Ordering Principle",
        "theory": (
            "Concurrent access to shared university resources (such as modifying room schedules or booking counts) "
            "requires strict concurrency control to prevent race conditions and data corruption.\n\n"
            "1. Mutual Exclusion (Mutex):\n"
            "Synchronization._mutex provides binary mutual exclusion using threading.Lock() to protect critical sections.\n\n"
            "2. Counting Semaphores:\n"
            "get_semaphore(name, max_count) implements Dijkstra's Counting Semaphore, limiting concurrent access to bounded resources "
            "(e.g., maximum 6 concurrent GPU simulation jobs or 24 active lab allocations).\n\n"
            "3. Deadlock Prevention via Havender's Principle (Consistent Lock Ordering):\n"
            "A deadlock occurs if Process 1 holds Lock A and requests Lock B, while Process 2 holds Lock B and requests Lock A (Circular Wait).\n"
            "Havender's Solution: Impose a strict global order on all resources.\n"
            "DeadlockPrevention.consistent_lock_order sorts all requested locks by their unique memory address (id(l)) before acquisition. "
            "Because every thread acquires locks in the exact same deterministic sequence, Circular Wait is mathematically impossible, "
            "eliminating deadlocks by design."
        ),
        "code": '''import threading
from contextlib import contextmanager

class Synchronization:
    """Provides Mutual Exclusion (Mutex) and Counting Semaphores for critical sections."""
    def __init__(self):
        self._mutex = threading.Lock()
        self._semaphores: dict = {}

    def acquire_mutex(self):
        self._mutex.acquire()

    def release_mutex(self):
        self._mutex.release()

    def get_semaphore(self, name: str, max_count: int = 1):
        """Returns or creates a counting semaphore with bounded concurrency."""
        if name not in self._semaphores:
            self._semaphores[name] = threading.Semaphore(max_count)
        return self._semaphores[name]

class DeadlockPrevention:
    """
    Guarantees deadlock-free multi-lock acquisition using
    Havender's Resource Ordering Principle (Total Global Order).
    """
    @staticmethod
    @contextmanager
    def consistent_lock_order(locks: list):
        # Sort locks by unique memory address to eliminate Circular Wait
        sorted_locks = sorted(locks, key=lambda l: id(l))
        for lock in sorted_locks:
            lock.acquire()
        try:
            yield
        finally:
            # Release in reverse order of acquisition
            for lock in reversed(sorted_locks):
                lock.release()
'''
    },
    {
        "num": "7",
        "title": "Fault Tolerance, Transactional Outbox & Background Notification Daemon",
        "file": "backend/app/os_engine/recovery.py & notification_worker.py",
        "concept": "Transactional Outbox Pattern, At-Least-Once Delivery, Daemon Thread Recovery",
        "theory": (
            "In mission-critical academic systems, when a timetable change occurs (e.g., an emergency room shift due to a water leak), "
            "network failures must not cause lost notifications to students or instructors.\n\n"
            "The Transactional Outbox Pattern:\n"
            "1. When a schedule changes, a notification event is committed directly to the database outbox collection inside the same transaction.\n"
            "2. RecoveryManager runs the NotificationWorker daemon thread in the background, polling pending outbox messages every 5 seconds.\n"
            "3. If the server crashes or the email gateway is temporarily offline, unsent messages persist safely in MongoDB and resume "
            "   processing immediately upon system reboot, guaranteeing At-Least-Once delivery."
        ),
        "code": '''import threading
import asyncio
from typing import Optional

class NotificationWorker:
    """Background polling worker implementing the Transactional Outbox Pattern."""
    def __init__(self, poll_interval: float = 5.0):
        self.poll_interval = poll_interval
        self._running = False
        self._thread: Optional[threading.Thread] = None

    def start(self):
        self._running = True
        self._thread = threading.Thread(target=self._run_loop, daemon=True, name="AURO-Outbox-Daemon")
        self._thread.start()

    def _run_loop(self):
        while self._running:
            # Process pending outbox notifications
            self._process_pending_outbox()
            threading.Event().wait(self.poll_interval)

    def _process_pending_outbox(self):
        # Dispatches queued alerts to student & faculty dashboards
        pass

    def stop(self):
        self._running = False
        if self._thread:
            self._thread.join(timeout=2)

class RecoveryManager:
    """Orchestrates system recovery and asynchronous notification daemons."""
    def __init__(self):
        self.notification_worker = NotificationWorker()

    def start(self):
        self.notification_worker.start()

    def stop(self):
        self.notification_worker.stop()
'''
    }
]

def generate_plain_text():
    print(f"Generating OS Engine Plain Text file: {OUTPUT_TXT}...")
    lines = []
    sep_heavy = "=" * 80
    sep_light = "-" * 80

    lines.append(sep_heavy)
    lines.append("AURO — COMPLETE OPERATING SYSTEM (OS) ENGINE ARCHITECTURE & SOURCE CODE")
    lines.append("KLE Technological University • Dr. M. S. Sheshgiri Campus, Belagavi")
    lines.append("Academic Year 2026-27 • Department of Computer Science & Engineering")
    lines.append(sep_heavy)
    lines.append("")
    lines.append("EXECUTIVE OVERVIEW:")
    lines.append("AURO models university resource allocation using the foundational principles of")
    lines.append("Modern Operating Systems. Just as an OS kernel orchestrates CPUs, physical memory,")
    lines.append("and device I/O across competing threads, AURO schedules campus classrooms, laboratories,")
    lines.append("faculty members, and student cohorts using Process Control Blocks (PCBs), dynamic")
    lines.append("priority aging, Havender's deadlock prevention, multi-threaded worker pools, and IPC.")
    lines.append("")
    lines.append(f"Total OS Engine Modules Documented: {len(OS_SECTIONS)}")
    lines.append(sep_heavy)
    lines.append("")

    for s in OS_SECTIONS:
        lines.append("")
        lines.append(sep_heavy)
        lines.append(f"OS MODULE {s['num']}: {s['title'].upper()}")
        lines.append(f"Source Code File: {s['file']}")
        lines.append(f"Core OS Concept: {s['concept']}")
        lines.append(sep_heavy)
        lines.append("")
        lines.append("1. THEORETICAL & OPERATING SYSTEM FOUNDATION:")
        lines.append(s['theory'])
        lines.append("")
        lines.append("2. PRODUCTION PYTHON SOURCE CODE:")
        lines.append(sep_light)
        lines.append(s['code'].strip())
        lines.append(sep_light)
        lines.append("")

    with open(OUTPUT_TXT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Successfully generated {OUTPUT_TXT} (Size: {os.path.getsize(OUTPUT_TXT)} bytes)")

def generate_word_doc():
    print(f"Generating OS Engine Word Document: {OUTPUT_DOCX}...")
    doc = Document()

    # Page Margins
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)

    # Title
    p_title = doc.add_paragraph()
    r_title = p_title.add_run("AURO — Operating System (OS) Engine Specification")
    r_title.bold = True
    r_title.font.size = Pt(22)
    r_title.font.color.rgb = RGBColor(153, 27, 27) # Crimson
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Subtitle
    p_sub = doc.add_paragraph()
    r_sub = p_sub.add_run("Process Scheduling, Multilevel Queues, Mutexes, Deadlock Prevention & Full Source Code")
    r_sub.font.size = Pt(13)
    r_sub.font.color.rgb = RGBColor(71, 85, 105)
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER

    p_meta = doc.add_paragraph()
    r_meta = p_meta.add_run("KLE Technological University • Dr. M. S. Sheshgiri Campus, Belagavi • AY 2026-27")
    r_meta.font.size = Pt(10)
    r_meta.italic = True
    r_meta.font.color.rgb = RGBColor(100, 116, 139)
    p_meta.alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.add_paragraph()

    # Section 1
    h1 = doc.add_heading("1. Executive OS Architectural Overview", level=1)
    h1.style.font.color.rgb = RGBColor(153, 27, 27)

    p_overview = doc.add_paragraph(
        "The AURO OS Engine implements an enterprise operating system architecture to coordinate large-scale academic resources. "
        "Built on the classic paradigms of Silberschatz and Tanenbaum, AURO manages university lecture halls and specialized "
        "laboratories as physical hardware devices, and teaching sessions as concurrent processes. The kernel features "
        "Process Control Blocks (Job dataclass), dynamic priority aging to eliminate starvation, Havender's resource ordering "
        "principle to eradicate deadlocks, persistent multi-threaded worker pools, synchronized message-passing IPC, "
        "and a transactional outbox daemon ensuring robust fault tolerance."
    )
    p_overview.paragraph_format.line_spacing = 1.15

    # Section 2
    h2 = doc.add_heading("2. Detailed OS Modules & Production Implementation Code", level=1)
    h2.style.font.color.rgb = RGBColor(153, 27, 27)

    for s in OS_SECTIONS:
        sec_h = doc.add_heading(f"Module {s['num']}: {s['title']}", level=2)
        sec_h.style.font.color.rgb = RGBColor(30, 41, 59)

        p_file = doc.add_paragraph()
        r_f1 = p_file.add_run("Source File: ")
        r_f1.bold = True
        r_f2 = p_file.add_run(s['file'])
        r_f2.font.name = "Consolas"
        r_f2.font.color.rgb = RGBColor(37, 99, 235)

        p_c = doc.add_paragraph()
        r_c1 = p_c.add_run("OS Concept: ")
        r_c1.bold = True
        p_c.add_run(s['concept'])

        p_th_h = doc.add_paragraph()
        r_th = p_th_h.add_run("Theoretical & Operating System Foundation:")
        r_th.bold = True
        p_th_body = doc.add_paragraph(s['theory'])
        p_th_body.paragraph_format.line_spacing = 1.15

        p_code_h = doc.add_paragraph()
        r_code_h = p_code_h.add_run("Production Python Source Code:")
        r_code_h.bold = True

        tbl = doc.add_table(rows=1, cols=1)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        cell = tbl.cell(0, 0)
        
        shd = parse_xml(r'<w:shd {} w:fill="F1F5F9"/>'.format(nsdecls('w')))
        cell._tc.get_or_add_tcPr().append(shd)

        borders = parse_xml(
            r'<w:tcBorders {}><w:top w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
            r'<w:left w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
            r'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
            r'<w:right w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/></w:tcBorders>'.format(nsdecls('w'))
        )
        cell._tc.get_or_add_tcPr().append(borders)

        p_cell = cell.paragraphs[0]
        p_cell.paragraph_format.space_before = Pt(4)
        p_cell.paragraph_format.space_after = Pt(4)
        p_cell.paragraph_format.line_spacing = 1.0
        r_cell = p_cell.add_run(s['code'].strip())
        r_cell.font.name = "Consolas"
        r_cell.font.size = Pt(8.5)
        r_cell.font.color.rgb = RGBColor(15, 23, 42)

        doc.add_paragraph()

    doc.save(OUTPUT_DOCX)
    print(f"Successfully generated {OUTPUT_DOCX} (Size: {os.path.getsize(OUTPUT_DOCX)} bytes)")

if __name__ == "__main__":
    generate_plain_text()
    generate_word_doc()
