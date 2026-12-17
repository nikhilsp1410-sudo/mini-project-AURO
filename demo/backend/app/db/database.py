"""
MongoDB Database Connection and Lifecycle Module for AURO.

Uses Motor (AsyncIOMotorClient) for asynchronous database operations with MongoDB.
"""

from typing import Optional
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from app.core.config import settings


class MongoDBManager:
    client: Optional[AsyncIOMotorClient] = None
    db: Optional[AsyncIOMotorDatabase] = None


mongodb_manager = MongoDBManager()


def get_mongo_url() -> str:
    if settings.MONGODB_URL:
        return settings.MONGODB_URL
    if settings.DATABASE_URL and settings.DATABASE_URL.startswith("mongodb"):
        return settings.DATABASE_URL
    return "mongodb://localhost:27017"


async def connect_to_mongo() -> AsyncIOMotorDatabase:
    """Initialize MongoDB connection client and database handle."""
    if mongodb_manager.db is not None:
        return mongodb_manager.db

    mongo_url = get_mongo_url()
    mongodb_manager.client = AsyncIOMotorClient(
        mongo_url,
        serverSelectionTimeoutMS=3000
    )
    mongodb_manager.db = mongodb_manager.client[settings.DATABASE_NAME]
    return mongodb_manager.db


async def close_mongo_connection():
    """Close MongoDB connection pool on shutdown."""
    if mongodb_manager.client:
        mongodb_manager.client.close()
        mongodb_manager.client = None
        mongodb_manager.db = None


async def get_db() -> AsyncIOMotorDatabase:
    """FastAPI dependency for accessing the active MongoDB database."""
    if mongodb_manager.db is None:
        await connect_to_mongo()
    return mongodb_manager.db

