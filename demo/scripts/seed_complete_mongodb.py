"""
Seeds all remaining AURO collections into local MongoDB (auro_db):
- departments (enriched with full overview snapshots from campus_data.json)
- users (all 13 role accounts with department & division fields)
- timetables (all multi-year & KLE Sem V timetable entries)
- notifications (student & faculty alerts)
- cancelled_classes (indexes for faculty slot release)
- bookings (normalized fields for frontend/backend sync)
"""

import os
import json
import re
import bcrypt
import pymongo
from datetime import datetime

MONGODB_URL = "mongodb://localhost:27017"
DB_NAME = "auro_db"

def hash_password(password: str) -> str:
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")

def parse_all_timetables_ts(path: str):
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
    idx = text.find("export const MASTER_TIMETABLES")
    arr_start = text.find("[", idx)
    arr_end = text.rfind("]")
    raw_json = text[arr_start:arr_end + 1]
    return json.loads(raw_json)

def main():
    client = pymongo.MongoClient(MONGODB_URL)
    db = client[DB_NAME]

    # 1. Enrich departments with full overview snapshots
    print("1. Updating departments with full overview snapshots...")
    with open("d:/mini project/demo/data/parsed/campus_data.json", "r", encoding="utf-8") as f:
        campus = json.load(f)
    for code, dept in campus.get("departments", {}).items():
        db["departments"].update_one(
            {"department_code": code},
            {"$set": {
                "department_code": code,
                "department_name": dept.get("name"),
                "overview": dept.get("overview", {}),
                "updated_at": datetime.utcnow()
            }},
            upsert=True
        )
    print(f"   ✓ Updated {len(campus.get('departments', {}))} departments.")

    # 2. Ensure all 13 demo users exist with department & division
    print("2. Ensuring all 13 role user accounts in users collection...")
    extra_users = [
        ("usr-coord-ece", "coordinator.ece@auro.edu", "Prof. Nandini Kulkarni (Timetable Officer ECE)", "coordinator", "ECE", "ececoord123", None),
        ("usr-coord-mech", "coordinator.mech@auro.edu", "Dr. Kiran M. Patil (Timetable Officer MECH)", "coordinator", "MECH", "mechcoord123", None),
        ("usr-coord-civil", "coordinator.civil@auro.edu", "Prof. Rohit S. Halemani (Timetable Officer Civil)", "coordinator", "CIVIL", "civilcoord123", None),
        ("usr-stu-a", "student.a@auro.edu", "Rohan Deshmukh (CSE Div A, Step Hall)", "student", "CSE", "student123", "A"),
        ("usr-stu-d", "student.d@auro.edu", "Pooja Hegde (CSE Div D AI, AI Room)", "student", "CSE", "student123", "D"),
    ]
    for uid, email, name, role, dept, pwd, div in extra_users:
        doc = {
            "user_id": uid,
            "email": email,
            "full_name": name,
            "role": role,
            "department": dept,
            "password_hash": hash_password(pwd),
            "is_active": True,
            "created_at": datetime.utcnow()
        }
        if div:
            doc["division"] = div
        db["users"].update_one({"email": email}, {"$set": doc}, upsert=True)
    print(f"   ✓ Total users in MongoDB: {db['users'].count_documents({})}")

    # 3. Seed timetables collection from allTimetables.ts
    print("3. Seeding timetables collection...")
    tt_col = db["timetables"]
    tt_col.create_index([("department", 1), ("year", 1), ("division", 1)])
    tt_col.create_index("id", unique=True)
    entries = parse_all_timetables_ts("d:/mini project/demo/frontend/src/data/allTimetables.ts")
    for e in entries:
        tt_col.update_one({"id": e["id"]}, {"$set": e}, upsert=True)
    print(f"   ✓ Upserted {len(entries)} master timetable entries.")

    # 4. Seed notifications collection
    print("4. Seeding notifications collection...")
    notif_col = db["notifications"]
    notif_col.create_index("id", unique=True)
    default_notifs = [
        {
            "id": "notif-1",
            "type": "booking",
            "title": "Extra Remedial Class Scheduled",
            "message": "Dr. Salma Shahapur has scheduled a Deep Learning remedial and doubt session for Division A.",
            "time": "08:00 AM – 09:00 AM",
            "date": "Tomorrow (Friday, Nov 27)",
            "facility": "Step Hall (Block A)",
            "department": "CSE",
            "isRead": False,
        },
        {
            "id": "notif-2",
            "type": "lab",
            "title": "Lab Practical Relocation Notice",
            "message": "Deep Learning Lab (Batch 1, Roll 1-60) will be conducted in the Advanced Computing Center with GPU clusters enabled.",
            "time": "01:30 PM – 03:30 PM",
            "date": "Friday, Nov 27",
            "facility": "Data Science & AI Lab (A-2)",
            "department": "CSE",
            "isRead": False,
        },
        {
            "id": "notif-3",
            "type": "schedule",
            "title": "Regular Class Confirmed: Microcontroller & Embedded Systems",
            "message": "Prof. Amey Muchandi will conduct ARM Cortex bus architecture lecture in your assigned lecture hall.",
            "time": "09:00 AM – 10:00 AM",
            "date": "Monday, Nov 30",
            "facility": "MB204 (Block A)",
            "department": "CSE",
            "isRead": True,
        },
        {
            "id": "notif-4",
            "type": "announcement",
            "title": "Mini-Project Phase 1 Demonstration",
            "message": "All batches must submit synopsis and Git repository URL to the evaluation panel by Thursday 05:00 PM.",
            "time": "01:30 PM – 04:30 PM",
            "date": "Thursday, Dec 03",
            "facility": "Project Lab (CS Wing)",
            "department": "CSE",
            "isRead": True,
        },
        {
            "id": "notif-5",
            "type": "exam",
            "title": "CIE-2 Timetable Publication",
            "message": "Continuous Internal Evaluation 2 schedule will commence from second week of December. Seating matrix will be posted shortly.",
            "time": "All Day",
            "date": "Dec 08 – Dec 12",
            "facility": "Main Examination Wing",
            "department": "CSE",
            "isRead": True,
        },
    ]
    for n in default_notifs:
        notif_col.update_one({"id": n["id"]}, {"$set": n}, upsert=True)
    print(f"   ✓ Upserted {len(default_notifs)} notifications.")

    # 5. Ensure indexes for cancelled_classes and bookings
    print("5. Creating indexes for cancelled_classes & bookings...")
    db["cancelled_classes"].create_index("id", unique=True)
    db["cancelled_classes"].create_index([("department", 1), ("rebooked_by", 1)])
    db["bookings"].create_index("booking_id", unique=True)
    db["bookings"].create_index([("facility", 1), ("date", 1), ("time_slot", 1)])
    print("   ✓ All MongoDB collections and indexes ready!")

if __name__ == "__main__":
    main()
