import asyncio
import json
from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.db.database import connect_to_mongo, close_mongo_connection, get_db
from app.websocket.manager import manager
from app.websocket import events
from app.api import routes as api_routes
from app.api.routes.notifications import dispatch_same_day_class_reminders


async def _reminder_loop(db):
    while True:
        try:
            await dispatch_same_day_class_reminders(db)
        except Exception:
            pass
        await asyncio.sleep(60)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: connect to MongoDB and create indexes
    db = await connect_to_mongo()
    # Create unique indexes for key collections
    await db["users"].create_index("email", unique=True)
    await db["departments"].create_index("department_code", unique=True)
    await db["courses"].create_index("course_code", unique=True)
    await db["faculty"].create_index("user_id")
    await db["assignments"].create_index("schedule_version_id")
    await db["notifications"].create_index("user_id")
    await db["audit_logs"].create_index("timestamp")
    print("MongoDB connected and indexes created.")
    reminder_task = asyncio.create_task(_reminder_loop(db))
    yield
    # Shutdown: stop reminder loop & close MongoDB connection
    reminder_task.cancel()
    await close_mongo_connection()
    print("MongoDB connection closed.")


app = FastAPI(
    title="AURO - Autonomous University Resource Orchestrator",
    version="2.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {"service": "AURO Backend", "version": "2.0.0", "status": "running"}


@app.get("/health")
async def health():
    db = await get_db()
    try:
        await db.command("ping")
        db_status = "connected"
    except Exception:
        db_status = "disconnected"
    return {"status": "healthy", "database": db_status}


app.include_router(api_routes.router, prefix="/api/v1")


@app.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    await manager.connect(websocket, client_id)
    try:
        while True:
            data = await websocket.receive_text()
            try:
                msg = json.loads(data)
                topic = msg.get("topic")
                if topic:
                    manager.subscribe(client_id, topic)
            except Exception:
                pass
    except WebSocketDisconnect:
        manager.disconnect(client_id)
