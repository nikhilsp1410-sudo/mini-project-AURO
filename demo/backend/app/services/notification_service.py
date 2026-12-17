"""
Notification Service for AURO (MongoDB).
Handles creating and managing notifications.
"""

from motor.motor_asyncio import AsyncIOMotorDatabase
from app.db.repositories import NotificationRepository, NotificationOutboxRepository


class NotificationService:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db
        self.notification_repo = NotificationRepository()
        self.outbox_repo = NotificationOutboxRepository()

    async def create_notification(self, user_id, title: str, message: str, notification_type: str):
        """Create a notification and add it to the outbox."""
        data = {
            "user_id": str(user_id),
            "title": title,
            "message": message,
            "notification_type": notification_type,
            "is_read": False,
            "is_delivered": False,
        }
        notif = await self.notification_repo.create(self.db, data)

        # Also add to outbox for async delivery
        outbox_data = {
            "user_id": str(user_id),
            "title": title,
            "message": message,
            "notification_type": notification_type,
            "status": "pending",
            "retry_count": 0,
        }
        await self.outbox_repo.create(self.db, outbox_data)

        return notif

    async def get_user_notifications(self, user_id, unread_only: bool = False):
        query = {"user_id": str(user_id)}
        if unread_only:
            query["is_read"] = False
        return await self.notification_repo.get_multi(self.db, query=query)

    async def mark_as_read(self, notification_id):
        return await self.notification_repo.update(self.db, notification_id, {"is_read": True})
