from typing import Dict, Set
from fastapi import WebSocket, WebSocketDisconnect
import json
import asyncio


class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.user_subscriptions: Dict[str, Set[str]] = {}

    async def connect(self, websocket: WebSocket, client_id: str):
        await websocket.accept()
        self.active_connections[client_id] = websocket

    def disconnect(self, client_id: str):
        self.active_connections.pop(client_id, None)
        self.user_subscriptions.pop(client_id, None)

    def subscribe(self, client_id: str, topic: str):
        self.user_subscriptions.setdefault(client_id, set()).add(topic)

    def unsubscribe(self, client_id: str, topic: str):
        if client_id in self.user_subscriptions:
            self.user_subscriptions[client_id].discard(topic)

    async def send_personal(self, client_id: str, message: dict):
        ws = self.active_connections.get(client_id)
        if ws:
            await ws.send_text(json.dumps(message))

    async def broadcast(self, message: dict, topic: str | None = None):
        data = json.dumps(message)
        for client_id, ws in self.active_connections.items():
            if topic is None or topic in self.user_subscriptions.get(client_id, set()):
                try:
                    await ws.send_text(data)
                except Exception:
                    pass

    async def broadcast_job_progress(self, client_id: str, job_id: str, progress: int):
        await self.send_personal(client_id, {
            "type": "JOB_PROGRESS",
            "job_id": job_id,
            "progress": progress,
        })

    async def broadcast_job_completed(self, client_id: str, job_id: str):
        await self.send_personal(client_id, {
            "type": "JOB_COMPLETED",
            "job_id": job_id,
        })

    async def broadcast_schedule_updated(self, topic: str = "schedule"):
        await self.broadcast({
            "type": "SCHEDULE_UPDATED",
        }, topic=topic)

    async def broadcast_notification(self, client_id: str, title: str, message: str):
        await self.send_personal(client_id, {
            "type": "NOTIFICATION",
            "title": title,
            "message": message,
        })


manager = ConnectionManager()