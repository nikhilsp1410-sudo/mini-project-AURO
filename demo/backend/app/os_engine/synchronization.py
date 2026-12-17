import threading


class Synchronization:
    def __init__(self):
        self._mutex = threading.Lock()
        self._semaphores: dict = {}

    def acquire_mutex(self):
        self._mutex.acquire()

    def release_mutex(self):
        self._mutex.release()

    def get_semaphore(self, name: str, max_count: int = 1):
        if name not in self._semaphores:
            self._semaphores[name] = threading.Semaphore(max_count)
        return self._semaphores[name]


class DeadlockPrevention:
    @staticmethod
    def consistent_lock_order(locks: list):
        locks.sort(key=lambda l: id(l))
        for lock in locks:
            lock.acquire()
        try:
            yield
        finally:
            for lock in reversed(locks):
                lock.release()