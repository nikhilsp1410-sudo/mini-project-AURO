"""
Seeds the local MongoDB database (auro_db) with complete university data:
- Users (Admin, HODs, Faculty, Students)
- Departments (CSE, ECE, MECH, CIVIL)
- Faculty (128 records)
- Courses (96 records)
- Students (all 4 divisions across Years 1-4 from updated Excel workbooks)
- Rooms & Laboratories
- Priority-Based Bookings
- Timetables
"""

import os
import openpyxl
import pymongo
import bcrypt
from datetime import datetime

MONGODB_URL = "mongodb://localhost:27017"
DB_NAME = "auro_db"

def hash_password(password: str) -> str:
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")

def main():
    print(f"Connecting to MongoDB at {MONGODB_URL}...")
    client = pymongo.MongoClient(MONGODB_URL)
    db = client[DB_NAME]
    
    data_dir = "d:/mini project/demo/data"

    # ================= 1. USERS =================
    print("\n1. Seeding Users collection...")
    users_col = db["users"]
    users_col.create_index("email", unique=True)
    
    users_data = [
        # Admin
        {
            "user_id": "usr-admin-01",
            "email": "admin@auro.edu",
            "full_name": "Dr. Praveen A. Ghorpade",
            "role": "admin",
            "department": "Academic Affairs",
            "password_hash": hash_password("admin123"),
            "designation": "Dean of Academics",
            "is_active": True,
            "created_at": datetime.utcnow()
        },
        # HODs
        {
            "user_id": "usr-hod-cse",
            "email": "hod.cse@auro.edu",
            "full_name": "Dr. Rajashri Khanai",
            "role": "coordinator",
            "department": "CSE",
            "password_hash": hash_password("admin123"),
            "designation": "Professor & HOD CSE",
            "is_active": True,
            "created_at": datetime.utcnow()
        },
        {
            "user_id": "usr-coord-cse",
            "email": "coordinator@auro.edu",
            "full_name": "Dr. Priyanka Gavade",
            "role": "coordinator",
            "department": "CSE",
            "password_hash": hash_password("coord123"),
            "designation": "Assistant Professor & Timetable Officer",
            "is_active": True,
            "created_at": datetime.utcnow()
        },
        {
            "user_id": "usr-hod-ece",
            "email": "hod.ece@auro.edu",
            "full_name": "Dr. Suresh R. Hebbar",
            "role": "coordinator",
            "department": "ECE",
            "password_hash": hash_password("ecehod123"),
            "designation": "Professor & HOD ECE",
            "is_active": True,
            "created_at": datetime.utcnow()
        },
        {
            "user_id": "usr-hod-mech",
            "email": "hod.mech@auro.edu",
            "full_name": "Dr. Anand V. Desai",
            "role": "coordinator",
            "department": "MECH",
            "password_hash": hash_password("mechhod123"),
            "designation": "Professor & HOD Mechanical",
            "is_active": True,
            "created_at": datetime.utcnow()
        },
        {
            "user_id": "usr-hod-civil",
            "email": "hod.civil@auro.edu",
            "full_name": "Dr. Meena S. Joshi",
            "role": "coordinator",
            "department": "CIVIL",
            "password_hash": hash_password("civilhod123"),
            "designation": "Professor & HOD Civil",
            "is_active": True,
            "created_at": datetime.utcnow()
        },
        # Faculty
        {
            "user_id": "usr-fac-salma",
            "email": "salma@auro.edu",
            "full_name": "Dr. Salma Shahapur",
            "role": "faculty",
            "department": "CSE",
            "password_hash": hash_password("faculty123"),
            "designation": "Associate Professor (Deep Learning)",
            "is_active": True,
            "created_at": datetime.utcnow()
        },
        {
            "user_id": "usr-fac-amey",
            "email": "amey@auro.edu",
            "full_name": "Prof. Amey Muchandi",
            "role": "faculty",
            "department": "CSE",
            "password_hash": hash_password("faculty123"),
            "designation": "Assistant Professor (Embedded Systems)",
            "is_active": True,
            "created_at": datetime.utcnow()
        },
        # Students
        {
            "user_id": "usr-stu-a",
            "email": "student.a@auro.edu",
            "full_name": "Rohan Deshmukh",
            "role": "student",
            "department": "CSE",
            "division": "A",
            "password_hash": hash_password("student123"),
            "designation": "B.E. Student (5th Sem, Div A)",
            "is_active": True,
            "created_at": datetime.utcnow()
        },
        {
            "user_id": "usr-stu-d",
            "email": "student.d@auro.edu",
            "full_name": "Pooja Hegde",
            "role": "student",
            "department": "CSE",
            "division": "D",
            "password_hash": hash_password("student123"),
            "designation": "B.E. Student (5th Sem, Div D AI)",
            "is_active": True,
            "created_at": datetime.utcnow()
        }
    ]

    for u in users_data:
        users_col.update_one({"email": u["email"]}, {"$set": u}, upsert=True)
    print(f"  ✓ Upserted {len(users_data)} core system users")

    # ================= 2. DEPARTMENTS =================
    print("\n2. Seeding Departments collection...")
    depts_col = db["departments"]
    depts_data = [
        {"code": "CSE", "name": "Computer Science & Engineering", "building": "Block A", "divisions_per_year": 4, "total_divisions": 16, "classrooms": 12},
        {"code": "ECE", "name": "Electronics & Communication Engineering", "building": "Block B", "divisions_per_year": 4, "total_divisions": 16, "classrooms": 12},
        {"code": "MECH", "name": "Mechanical Engineering", "building": "Block C", "divisions_per_year": 4, "total_divisions": 16, "classrooms": 12},
        {"code": "CIVIL", "name": "Civil Engineering", "building": "Block D", "divisions_per_year": 4, "total_divisions": 16, "classrooms": 12},
    ]
    for d in depts_data:
        depts_col.update_one({"code": d["code"]}, {"$set": d}, upsert=True)
    print(f"  ✓ Upserted {len(depts_data)} academic departments")

    # ================= 3. FACULTY (FROM EXCEL) =================
    print("\n3. Seeding Faculty collection from department workbooks...")
    faculty_col = db["faculty"]
    total_fac = 0
    
    for dept_code in ["CSE", "ECE", "MECH", "CIVIL"]:
        fpath = os.path.join(data_dir, f"AURO_{dept_code}_Department_Data_2026-27.xlsx")
        if not os.path.exists(fpath):
            continue
        wb = openpyxl.load_workbook(fpath, data_only=True)
        if "Faculty" in wb.sheetnames:
            ws = wb["Faculty"]
            for row in list(ws.iter_rows(values_only=True))[4:]:
                if row and row[1] and str(row[1]).strip():
                    name = str(row[1]).strip()
                    doc = {
                        "name": name,
                        "department": dept_code,
                        "designation": str(row[2]).strip() if len(row) > 2 and row[2] else "Faculty",
                        "cabin": str(row[3]).strip() if len(row) > 3 and row[3] else "",
                        "email": str(row[4]).strip() if len(row) > 4 and row[4] else f"{name.lower().replace(' ', '.')}@auro.edu",
                        "phone_ext": str(row[5]).strip() if len(row) > 5 and row[5] else "",
                        "specialization": str(row[6]).strip() if len(row) > 6 and row[6] else "",
                        "max_weekly_load": int(row[7]) if len(row) > 7 and isinstance(row[7], (int, float)) else 16,
                        "updated_at": datetime.utcnow()
                    }
                    faculty_col.update_one({"name": name, "department": dept_code}, {"$set": doc}, upsert=True)
                    total_fac += 1
    print(f"  ✓ Upserted {total_fac} faculty members across 4 departments")

    # ================= 4. COURSES (FROM EXCEL) =================
    print("\n4. Seeding Courses collection from department workbooks...")
    courses_col = db["courses"]
    total_courses = 0
    
    for dept_code in ["CSE", "ECE", "MECH", "CIVIL"]:
        fpath = os.path.join(data_dir, f"AURO_{dept_code}_Department_Data_2026-27.xlsx")
        if not os.path.exists(fpath):
            continue
        wb = openpyxl.load_workbook(fpath, data_only=True)
        if "Courses" in wb.sheetnames:
            ws = wb["Courses"]
            for row in list(ws.iter_rows(values_only=True))[4:]:
                if row and row[2] and str(row[2]).strip():
                    code = str(row[2]).strip()
                    doc = {
                        "code": code,
                        "title": str(row[3]).strip() if len(row) > 3 and row[3] else "",
                        "department": dept_code,
                        "year": str(row[0]).strip() if row[0] else "",
                        "semester": str(row[1]).strip() if row[1] else "",
                        "type": str(row[4]).strip() if len(row) > 4 and row[4] else "Theory",
                        "ltps": str(row[5]).strip() if len(row) > 5 and row[5] else "3-0-0-0",
                        "credits": row[6] if len(row) > 6 and row[6] is not None else 3,
                        "assigned_lab_venue": str(row[9]).strip() if len(row) > 9 and row[9] else "",
                        "suggested_faculty": str(row[10]).strip() if len(row) > 10 and row[10] else "",
                        "updated_at": datetime.utcnow()
                    }
                    courses_col.update_one({"code": code, "department": dept_code}, {"$set": doc}, upsert=True)
                    total_courses += 1
    print(f"  ✓ Upserted {total_courses} courses across 4 departments")

    # ================= 5. STUDENTS (ALL 4 DIVISIONS PER YEAR) =================
    print("\n5. Seeding Students collection from updated 4-division sheets...")
    students_col = db["students"]
    students_col.create_index([("department", 1), ("year", 1), ("division", 1)])
    students_col.create_index("usn", unique=True)
    
    total_students = 0
    for dept_code in ["CSE", "ECE", "MECH", "CIVIL"]:
        fpath = os.path.join(data_dir, f"AURO_{dept_code}_Department_Data_2026-27.xlsx")
        if not os.path.exists(fpath):
            continue
        wb = openpyxl.load_workbook(fpath, data_only=True)
        for year_num in [1, 2, 3, 4]:
            year_sheet = f"Year {year_num}"
            if year_sheet not in wb.sheetnames:
                continue
            ws = wb[year_sheet]
            for row in list(ws.iter_rows(values_only=True))[4:]:
                # [Roll No, USN, Student Name, Email, Lab Batch, Division, Password]
                if row and len(row) >= 6 and row[1] and row[2]:
                    div = str(row[5]).strip() if row[5] else ""
                    if div in ['A', 'B', 'C', 'D']:
                        usn = str(row[1]).strip()
                        doc = {
                            "usn": usn,
                            "roll_no": row[0],
                            "name": str(row[2]).strip(),
                            "email": str(row[3]).strip() if len(row) > 3 and row[3] else f"{usn.lower()}@auro.edu",
                            "lab_batch": str(row[4]).strip() if len(row) > 4 and row[4] else "Batch 1",
                            "division": div,
                            "year": year_num,
                            "department": dept_code,
                            "created_at": datetime.utcnow()
                        }
                        students_col.update_one({"usn": usn}, {"$set": doc}, upsert=True)
                        total_students += 1
    print(f"  ✓ Upserted {total_students} students across all 4 departments and 4 divisions")

    # ================= 6. PRIORITY-BASED BOOKINGS & ALLOCATIONS =================
    print("\n6. Seeding Priority-Based Bookings & Reports collection...")
    bookings_col = db["bookings"]
    
    sample_bookings = [
        {
            "booking_id": "BK-2026-001",
            "faculty_name": "Dr. Salma Shahapur",
            "faculty_email": "salma@auro.edu",
            "department": "CSE",
            "facility": "Data Science & AI Lab (A-2)",
            "date": "2026-11-27",
            "time_slot": "01:30 - 03:30 (2-Hr Lab Block)",
            "course": "26ECSP309 - Deep Learning Lab",
            "division": "A",
            "batch": "Batch 1",
            "purpose": "PyTorch Model Training Practical Assessment",
            "priority": "CRITICAL",
            "priority_score": 100,
            "status": "Auto-Approved",
            "system_resolution": "Autonomous priority match. Facility allocated without conflict.",
            "hod_notified": True,
            "created_at": datetime.utcnow()
        },
        {
            "booking_id": "BK-2026-002",
            "faculty_name": "Prof. Amey Muchandi",
            "faculty_email": "amey@auro.edu",
            "department": "CSE",
            "facility": "Networks & OS Lab (A-3)",
            "date": "2026-11-28",
            "time_slot": "11:30 - 12:30",
            "course": "26ECSC313 - Embedded Systems",
            "division": "B",
            "batch": "Full Division",
            "purpose": "ARM Cortex Real-Time Interfacing Demo",
            "priority": "HIGH",
            "priority_score": 85,
            "status": "Auto-Approved",
            "system_resolution": "Approved via academic slot priority rule. Zero schedule collision.",
            "hod_notified": True,
            "created_at": datetime.utcnow()
        },
        {
            "booking_id": "BK-2026-003",
            "faculty_name": "Dr. Santosh Pattar",
            "faculty_email": "santosh.pattar@auro.edu",
            "department": "CSE",
            "facility": "Project Lab",
            "date": "2026-11-29",
            "time_slot": "01:30 - 05:30 (4-Hr Continuous)",
            "course": "26ECSE346 - AI Assisted Soft. Dev. Lab",
            "division": "C",
            "batch": "Batch 2",
            "purpose": "Capstone Sprint Review & Model Deployment",
            "priority": "HIGH",
            "priority_score": 85,
            "status": "Auto-Approved",
            "system_resolution": "High academic weight. Continuous slot reserved.",
            "hod_notified": True,
            "created_at": datetime.utcnow()
        },
        {
            "booking_id": "BK-2026-004",
            "faculty_name": "Prof. U. V. Somanatti",
            "faculty_email": "somanatti@auro.edu",
            "department": "CSE",
            "facility": "Step Hall",
            "date": "2026-11-30",
            "time_slot": "08:00 - 09:00",
            "course": "25ECSC304 - Cryptography & Network Security",
            "division": "A",
            "batch": "Full Division",
            "purpose": "Remedial Lecture & TLS Handshake Walkthrough",
            "priority": "MEDIUM",
            "priority_score": 60,
            "status": "Auto-Approved",
            "system_resolution": "Slot available in Step Hall amphitheater. Reserved.",
            "hod_notified": True,
            "created_at": datetime.utcnow()
        },
        {
            "booking_id": "BK-2026-005",
            "faculty_name": "Dr. Ryan Dias",
            "faculty_email": "ryan.dias@auro.edu",
            "department": "CSE",
            "facility": "Network Lab",
            "date": "2026-12-01",
            "time_slot": "10:30 - 12:30",
            "course": "26ECSC312 - Wireless Networks",
            "division": "A",
            "batch": "Full Division",
            "purpose": "Packet Tracer Mesh Topology Experiment",
            "priority": "MEDIUM",
            "priority_score": 60,
            "status": "Auto-Approved",
            "system_resolution": "Reserved based on equipment headroom.",
            "hod_notified": True,
            "created_at": datetime.utcnow()
        }
    ]

    for b in sample_bookings:
        bookings_col.update_one({"booking_id": b["booking_id"]}, {"$set": b}, upsert=True)
    print(f"  ✓ Upserted {len(sample_bookings)} priority-resolved bookings")

    print(f"\n==========================================")
    print(f"MongoDB Seeding Complete for '{DB_NAME}'!")
    print(f"Collections now active: {db.list_collection_names()}")
    print(f"==========================================")

if __name__ == "__main__":
    main()
