from app.os_engine.coordinator import WorkerPool, JobQueue, Job, JobPriority, JobState


class OSManager:
    def __init__(self, num_workers: int = 4):
        self.job_queue = JobQueue()
        self.worker_pool = WorkerPool(num_workers=num_workers)
        self._handler: Optional[callable] = None

    def set_handler(self, handler: callable):
        self._handler = handler

    def start(self):
        self.worker_pool.start(self.job_queue, self._handler)

    def stop(self):
        self.worker_pool.stop()

    def submit_job(self, job_type: str, priority: JobPriority, payload: dict,
                   schedule_version_id: str = None) -> str:
        import uuid
        from datetime import datetime
        job = Job(
            job_id=str(uuid.uuid4()),
            job_type=job_type,
            priority=priority,
            schedule_version_id=schedule_version_id,
            payload=payload,
            creation_time=datetime.now(),
        )
        self.job_queue.enqueue(job)
        self.job_queue.update_state(job.job_id, JobState.QUEUED)
        return job.job_id

    def get_job_status(self, job_id: str) -> Optional[Job]:
        return self.job_queue.get_job(job_id)