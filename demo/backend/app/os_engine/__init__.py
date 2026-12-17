from app.os_engine.coordinator import JobQueue, Job, JobPriority, JobState, OSManager, AgingScheduler
from app.os_engine.worker import Worker
from app.os_engine.worker_pool import WorkerPool
from app.os_engine.ipc import IPC
from app.os_engine.synchronization import Synchronization, DeadlockPrevention
from app.os_engine.recovery import RecoveryManager


class OSEngine:
    def __init__(self, num_workers: int = 4):
        self.job_queue = JobQueue()
        self.manager = OSManager(num_workers=num_workers)
        self.ipc = IPC()
        self.sync = Synchronization()
        self.aging = AgingScheduler()
        self.recovery = RecoveryManager()

    def start(self, handler):
        self.manager.set_handler(handler)
        self.manager.start()
        self.recovery.start()

    def stop(self):
        self.manager.stop()
        self.recovery.stop()

    def submit(self, job_type: str, priority: JobPriority, payload: dict,
               schedule_version_id: str = None) -> str:
        return self.manager.submit_job(job_type, priority, payload, schedule_version_id)

    def get_status(self, job_id: str):
        return self.manager.get_job_status(job_id)