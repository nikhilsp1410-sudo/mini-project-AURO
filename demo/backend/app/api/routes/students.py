from fastapi import APIRouter, Depends, Query, HTTPException, status, Header
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import Optional, List, Dict, Any
from app.db.database import get_db
from app.core.security import decode_access_token

router = APIRouter()

async def get_optional_user(
    authorization: Optional[str] = Header(None),
    db: AsyncIOMotorDatabase = Depends(get_db)
) -> Optional[dict]:
    """Helper to extract user context from bearer token if provided."""
    if not authorization or not authorization.startswith("Bearer "):
        return None
    token = authorization.split(" ")[1]
    payload = decode_access_token(token)
    if not payload or not payload.get("sub"):
        return None
    user = await db["users"].find_one({"email": payload["sub"]})
    return user

@router.get("/")
async def list_students(
    department: Optional[str] = Query(None, description="Department code (e.g. CSE, ECE, MECH, CIVIL)"),
    year: Optional[int] = Query(None, description="Academic Year (1, 2, 3, 4)"),
    division: Optional[str] = Query(None, description="Division (A, B, C, D)"),
    search: Optional[str] = Query(None, description="Search by name, USN, or roll number"),
    limit: int = Query(100, ge=1, le=1000),
    skip: int = Query(0, ge=0),
    db: AsyncIOMotorDatabase = Depends(get_db),
    current_user: Optional[dict] = Depends(get_optional_user)
):
    """
    Returns student records from MongoDB.
    Strict Department Isolation Rule:
    - Admin (Dean of Academics) has complete access across all 4 departments and all students.
    - HOD / Coordinator is strictly restricted to their own department's students.
    """
    filter_query: Dict[str, Any] = {}

    # Department Isolation Enforcement
    if current_user:
        user_role = current_user.get("role")
        user_dept = current_user.get("department")

        if user_role == "admin":
            # Admin can query all departments or filter by any chosen department
            if department:
                filter_query["department"] = department.upper()
        else:
            # HOD/Faculty/Students are strictly restricted to their department only
            if user_dept and user_dept in ["CSE", "ECE", "MECH", "CIVIL"]:
                filter_query["department"] = user_dept
            elif department:
                filter_query["department"] = department.upper()
    else:
        if department:
            filter_query["department"] = department.upper()

    if year:
        filter_query["year"] = int(year)
    if division:
        filter_query["division"] = division.upper()
    if search:
        search_regex = {"$regex": search.strip(), "$options": "i"}
        filter_query["$or"] = [
            {"name": search_regex},
            {"usn": search_regex},
            {"email": search_regex}
        ]

    students_col = db["students"]
    total = await students_col.count_documents(filter_query)
    cursor = students_col.find(filter_query, {"_id": 0}).sort([("department", 1), ("year", 1), ("division", 1), ("roll_no", 1)]).skip(skip).limit(limit)
    students = await cursor.to_list(length=limit)

    return {
        "total": total,
        "count": len(students),
        "skip": skip,
        "limit": limit,
        "department_scope": filter_query.get("department", "ALL_CAMPUS"),
        "students": students
    }

@router.get("/stats")
async def get_student_stats(
    department: Optional[str] = Query(None),
    db: AsyncIOMotorDatabase = Depends(get_db),
    current_user: Optional[dict] = Depends(get_optional_user)
):
    """
    Returns demographic statistics across departments, years, and divisions.
    Enforces department isolation for non-admin users.
    """
    students_col = db["students"]
    match_query = {}

    if current_user and current_user.get("role") != "admin":
        user_dept = current_user.get("department")
        if user_dept and user_dept in ["CSE", "ECE", "MECH", "CIVIL"]:
            match_query["department"] = user_dept
    elif department:
        match_query["department"] = department.upper()

    pipeline = [
        {"$match": match_query} if match_query else {"$match": {}},
        {
            "$group": {
                "_id": {
                    "department": "$department",
                    "year": "$year",
                    "division": "$division"
                },
                "count": {"$sum": 1}
            }
        },
        {"$sort": {"_id.department": 1, "_id.year": 1, "_id.division": 1}}
    ]
    cursor = students_col.aggregate(pipeline)
    breakdown = await cursor.to_list(length=200)

    total_count = await students_col.count_documents(match_query)

    return {
        "total_enrolled": total_count,
        "department_scope": match_query.get("department", "ALL_CAMPUS"),
        "breakdown": breakdown
    }
