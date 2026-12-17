"""
Seed demo accounts into MongoDB for AURO.
Run this when MongoDB is running.
"""

import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import bcrypt
import os

MONGODB_URL = os.environ.get("MONGODB_URL", "mongodb://localhost:27017")
DATABASE_NAME = os.environ.get("DATABASE_NAME", "auro_db")

DEMO_USERS = [
    {
        "user_id": "user-admin-001",
        "email": "admin@auro.edu",
        "full_name": "System Administrator",
        "role": "admin",
        "password": "admin123",
        "is_active": True
    },
    {
        "user_id": "user-hod-001",
        "email": "hod.cse@auro.edu",
        "full_name": "Dr. Rajashri Khanai",
        "role": "coordinator",
        "password": "admin123",
        "is_active": True
    },
    {
        "user_id": "user-fac-001",
        "email": "salma@auro.edu",
        "full_name": "Dr. Salma Shahapur",
        "role": "faculty",
        "password": "faculty123",
        "is_active": True
    },
    {
        "user_id": "user-stu-001",
        "email": "student.a@auro.edu",
        "full_name": "Student (CSE Div A)",
        "role": "student",
        "password": "student123",
        "is_active": True
    }
]

async def seed():
    client = AsyncIOMotorClient(MONGODB_URL)
    db = client[DATABASE_NAME]
    users_col = db["users"]

    for u in DEMO_USERS:
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(u["password"].encode("utf-8"), salt).decode("utf-8")
        doc = {
            "user_id": u["user_id"],
            "email": u["email"],
            "full_name": u["full_name"],
            "role": u["role"],
            "password_hash": hashed,
            "is_active": True
        }
        await users_col.update_one(
            {"email": u["email"]},
            {"$set": doc},
            upsert=True
        )
        print(f"Seeded: {u['email']} ({u['role']})")

    client.close()
    print("Demo accounts seeding complete.")

if __name__ == "__main__":
    asyncio.run(seed())
