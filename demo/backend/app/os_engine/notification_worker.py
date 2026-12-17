from typing import Optional
from app.db.database import AsyncSessionLocal
from app.services.notification_service import NotificationService


class NotificationWorker:
    def __init__(self, poll_interval: float = 5.0):
        self.poll_interval = poll_interval
        self._running = False

    async def process_outbox(self):
        async with AsyncSessionLocal() as db:
            service = NotificationService(db)
            # Process pending outbox entries
            pass

    def start(self):
        self._running = True

    def stop(self):
        self._running = False