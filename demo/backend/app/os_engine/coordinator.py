from typing import Dict, List, Optional, Any, Callable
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


class WorkerPool:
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
        for _ in range(self.num_workers):
            t = threading.Thread(target=self._worker_loop, daemon=True)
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


class AgingScheduler:
    def __init__(self, aging_interval: float = 300.0):
        self.aging_interval = aging_interval

    def effective_priority(self, base_priority: int, time_waiting: float) -> int:
        return max(0, base_priority - int(time_waiting / self.aging_interval))