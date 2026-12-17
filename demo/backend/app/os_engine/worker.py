from typing import Any, Callable, Optional
from app.os_engine.coordinator import Job, JobState, JobPriority


class Worker:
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