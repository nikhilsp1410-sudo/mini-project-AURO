from fastapi import APIRouter, Depends, Query, HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import Optional, Dict, Any
from datetime import datetime
from app.db.database import get_db
from app.websocket.manager import manager

router = APIRouter()


async def dispatch_same_day_class_reminders(db: AsyncIOMotorDatabase) -> int:
    """
    Checks for Auto-Approved bookings scheduled for TODAY whose same-day
    reminder has not yet been dispatched, and creates a fresh notification
    for the respective division students, HOD, and Admin.
    """
    today_iso = datetime.now().strftime("%Y-%m-%d")
    bookings_col = db["bookings"]
    notif_col = db["notifications"]

    due_bookings = await bookings_col.find({
        "date": today_iso,
        "status": "Auto-Approved",
        "day_reminder_sent": {"$ne": True},
    }).to_list(length=200)

    sent_count = 0
    for bk in due_bookings:
        dept = (bk.get("department") or "CSE").upper()
        div = (bk.get("division") or "A").upper()
        reminder_id = f"notif-rem-{bk.get('booking_id')}"

        # Idempotent insert so reminder is never duplicated
        existing = await notif_col.find_one({"id": reminder_id})
        if not existing:
            notif_doc = {
                "id": reminder_id,
                "type": "booking",
                "isReminder": True,
                "title": f"Today's Class Reminder ({dept} - Div {div}): {bk.get('course')}",
                "message": (
                    f"Reminder: {bk.get('faculty_name')} has a scheduled class TODAY ({today_iso} at {bk.get('time_slot')}) "
                    f"for {dept} Division {div} ({bk.get('batch', 'Full Division')}) in {bk.get('facility')}."
                ),
                "time": bk.get("time_slot", ""),
                "date": today_iso,
                "facility": bk.get("facility", ""),
                "department": dept,
                "division": div,
                "target_roles": ["student", "coordinator", "admin"],
                "isRead": False,
                "created_at": datetime.utcnow().isoformat(),
            }
            await notif_col.insert_one(dict(notif_doc))
            await manager.broadcast({"type": "CLASS_REMINDER", "notification": notif_doc})
            sent_count += 1

        await bookings_col.update_one(
            {"booking_id": bk.get("booking_id")},
            {"$set": {"day_reminder_sent": True}}
        )

    return sent_count


@router.get("/")
async def list_notifications(
    department: Optional[str] = Query(None),
    division: Optional[str] = Query(None),
    role: Optional[str] = Query(None),
    limit: int = Query(100, ge=1, le=500),
    db: AsyncIOMotorDatabase = Depends(get_db),
):
    """
    Fetches real-time notifications directly from MongoDB `notifications` collection.
    Automatically dispatches any due same-day class reminders before returning.
    """
    await dispatch_same_day_class_reminders(db)

    query: Dict[str, Any] = {}
    role_low = (role or "").lower()

    if role_low == "admin":
        if department:
            query["department"] = {"$in": [department.upper(), "ALL"]}
    elif role_low in ("coordinator", "hod", "faculty"):
        if department:
            query["department"] = {"$in": [department.upper(), "ALL"]}
    else:
        if department:
            query["department"] = {"$in": [department.upper(), "ALL"]}
        if division:
            query["division"] = {"$in": [division.upper(), "ALL"]}

    cursor = db["notifications"].find(query, {"_id": 0}).sort("created_at", -1).limit(limit)
    items = await cursor.to_list(length=limit)
    return items


@router.patch("/{notif_id}/read")
async def mark_read(
    notif_id: str,
    is_read: bool = Query(True),
    db: AsyncIOMotorDatabase = Depends(get_db),
):
    res = await db["notifications"].find_one_and_update(
        {"id": notif_id},
        {"$set": {"isRead": is_read}},
        projection={"_id": 0},
        return_document=True,
    )
    if not res:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found")
    return res


@router.post("/mark-all-read")
async def mark_all_read(
    department: Optional[str] = Query(None),
    division: Optional[str] = Query(None),
    role: Optional[str] = Query(None),
    db: AsyncIOMotorDatabase = Depends(get_db),
):
    query: Dict[str, Any] = {}
    if (role or "").lower() != "admin":
        if department:
            query["department"] = department.upper()
        if (role or "").lower() == "student" and division:
            query["division"] = division.upper()
    res = await db["notifications"].update_many(query, {"$set": {"isRead": True}})
    return {"updated": res.modified_count}
