from fastapi import APIRouter, Depends, Query
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import Optional, Dict, Any
from app.db.database import get_db

router = APIRouter()

@router.get("/")
async def get_timetables(
    department: Optional[str] = Query(None),
    year: Optional[str] = Query(None),
    division: Optional[str] = Query(None),
    faculty: Optional[str] = Query(None),
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    """
    Fetches timetable entries directly from MongoDB `timetables` collection.
    """
    query: Dict[str, Any] = {}
    if department:
        query["department"] = department.upper()
    if year:
        query["year"] = year.upper()
    if division:
        query["division"] = division.upper()
    if faculty:
        query["faculty"] = {"$regex": faculty.strip(), "$options": "i"}

    cursor = db["timetables"].find(query, {"_id": 0}).sort([("department", 1), ("year", 1), ("division", 1)])
    entries = await cursor.to_list(length=5000)
    return {
        "total": len(entries),
        "entries": entries
    }

@router.get("/campus-overview")
async def get_campus_overview(db: AsyncIOMotorDatabase = Depends(get_db)):
    """
    Returns full university departments, faculty, and courses directly from MongoDB.
    """
    depts_docs = await db["departments"].find({}, {"_id": 0}).to_list(length=20)
    faculty_docs = await db["faculty"].find({}, {"_id": 0}).to_list(length=500)
    courses_docs = await db["courses"].find({}, {"_id": 0}).to_list(length=500)

    departments_map: Dict[str, Any] = {}
    for d in depts_docs:
        code = d.get("department_code") or d.get("code")
        if not code:
            continue
        dept_fac = [f for f in faculty_docs if f.get("department") == code]
        dept_crs = [c for c in courses_docs if c.get("department") == code]
        departments_map[code] = {
            "code": code,
            "name": d.get("department_name") or d.get("name"),
            "overview": d.get("overview") or {"snapshot": d.get("snapshot", {})},
            "faculty": [
                {
                    "name": f.get("name"),
                    "designation": f.get("designation"),
                    "office": f.get("cabin"),
                    "email": f.get("email"),
                    "phoneExt": f.get("phone_ext"),
                    "specialization": f.get("specialization"),
                    "loadCap": str(f.get("max_weekly_load", 16))
                }
                for f in dept_fac
            ],
            "courses": dept_crs,
            "facultyCount": len(dept_fac),
            "courseCount": len(dept_crs)
        }

    return {
        "departments": departments_map,
        "totalFaculty": len(faculty_docs),
        "totalCourses": len(courses_docs)
    }
