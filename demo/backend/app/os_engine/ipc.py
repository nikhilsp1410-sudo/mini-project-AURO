import queue
from typing import Any


class IPCQueue:
    def __init__(self):
        self._queue: queue.Queue = queue.Queue()

    def send(self, message: Any):
        self._queue.put(message)

    def receive(self, block: bool = True, timeout: float | None = None) -> Any | None:
        try:
            return self._queue.get(block=block, timeout=timeout)
        except queue.Empty:
            return None

    def is_empty(self) -> bool:
        return self._queue.empty()


class IPC:
    def __init__(self):
        self.coordinator_to_worker = IPCQueue()
        self.worker_to_result = IPCQueue()