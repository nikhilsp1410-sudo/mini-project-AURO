"""
Parses the 5 official department Excel workbooks in demo/data/
and exports clean JSON & TypeScript datasets for the AURO system.
"""

import os
import json
import openpyxl

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
OUTPUT_JSON_DIR = os.path.join(DATA_DIR, "parsed")
os.makedirs(OUTPUT_JSON_DIR, exist_ok=True)

DEPTS = ["CSE", "ECE", "MECH", "CIVIL"]
DEPT_NAMES = {
    "CSE": "Computer Science & Engineering",
    "ECE": "Electronics & Communication Engineering",
    "MECH": "Mechanical Engineering",
    "CIVIL": "Civil Engineering"
}

def parse_overview_sheet(sheet):
    rows = list(sheet.iter_rows(values_only=True))
    info = {"title": rows[0][0] if rows else "", "snapshot": {}}
    for row in rows[4:18]:
        if row and row[0] and row[1]:
            key = str(row[0]).strip()
            val = str(row[1]).strip()
            info["snapshot"][key] = val
    return info

def parse_faculty_sheet(sheet, dept_code):
    faculty = []
    rows = list(sheet.iter_rows(values_only=True))
    header_idx = -1
    for i, r in enumerate(rows[:6]):
        if r and any("Faculty Name" in str(c) or "Name" in str(c) for c in r if c):
            header_idx = i
            break
    if header_idx == -1:
        header_idx = 3

    for r in rows[header_idx + 1:]:
        if not r or not r[1] or not str(r[1]).strip():
            continue
        # Cols: [Department, Faculty Name, Designation, Cabin, Email, Phone Ext, Subject Expertise, Load Cap]
        faculty.append({
            "name": str(r[1]).strip(),
            "designation": str(r[2]).strip() if len(r) > 2 and r[2] else "Faculty",
            "office": str(r[3]).strip() if len(r) > 3 and r[3] else "",
            "email": str(r[4]).strip() if len(r) > 4 and r[4] else "",
            "phoneExt": str(r[5]).strip() if len(r) > 5 and r[5] else "",
            "specialization": str(r[6]).strip() if len(r) > 6 and r[6] else "",
            "loadCap": str(r[7]).strip() if len(r) > 7 and r[7] else "16"
        })
    return faculty

def parse_courses_sheet(sheet):
    courses = []
    rows = list(sheet.iter_rows(values_only=True))
    header_idx = -1
    for i, r in enumerate(rows[:6]):
        if r and any("Course Code" in str(c) or "Code" in str(c) for c in r if c):
            header_idx = i
            break
    if header_idx == -1:
        header_idx = 3

    for r in rows[header_idx + 1:]:
        if not r or not r[2] or not str(r[2]).strip():
            continue
        # Cols: [Year, Semester, Course Code, Course Title, Type, L-T-P-S, Credits, Lectures/Wk, Labs/Wk, Assigned Lab Venue, Suggested Faculty]
        courses.append({
            "year": str(r[0]).strip() if r[0] else "",
            "semester": str(r[1]).strip() if r[1] else "",
            "code": str(r[2]).strip(),
            "title": str(r[3]).strip() if len(r) > 3 and r[3] else "",
            "type": str(r[4]).strip() if len(r) > 4 and r[4] else "Theory",
            "ltps": str(r[5]).strip() if len(r) > 5 and r[5] else "3-0-0-0",
            "credits": r[6] if len(r) > 6 and r[6] is not None else 3,
            "lecturesPerWeek": r[7] if len(r) > 7 and r[7] is not None else 3,
            "labsPerWeek": r[8] if len(r) > 8 and r[8] is not None else "-",
            "labVenue": str(r[9]).strip() if len(r) > 9 and r[9] else "",
            "suggestedFaculty": str(r[10]).strip() if len(r) > 10 and r[10] else ""
        })
    return courses

def parse_logins_sheet(sheet, dept_code):
    logins = []
    rows = list(sheet.iter_rows(values_only=True))
    header_idx = -1
    for i, r in enumerate(rows[:6]):
        if r and any("Email" in str(c) for c in r if c):
            header_idx = i
            break
    if header_idx == -1:
        header_idx = 3

    for r in rows[header_idx + 1:]:
        if r and len(r) >= 5 and r[3] and "@" in str(r[3]):
            logins.append({
                "name": str(r[0]).strip() if r[0] else "",
                "role": str(r[1]).strip() if r[1] else "",
                "department": str(r[2]).strip() if r[2] else dept_code,
                "email": str(r[3]).strip() if r[3] else "",
                "password": str(r[4]).strip() if r[4] else "admin123",
                "office": str(r[5]).strip() if len(r) > 5 and r[5] else "",
                "notes": str(r[6]).strip() if len(r) > 6 and r[6] else ""
            })
    return logins

def main():
    campus_data = {
        "departments": {},
        "allFacultyCount": 0,
        "allCourseCount": 0,
        "logins": []
    }

    for dept in DEPTS:
        file_path = os.path.join(DATA_DIR, f"AURO_{dept}_Department_Data_2026-27.xlsx")
        if not os.path.exists(file_path):
            print(f"File not found: {file_path}")
            continue

        print(f"Processing {dept} from {file_path}...")
        wb = openpyxl.load_workbook(file_path, data_only=True)
        
        overview = parse_overview_sheet(wb["Overview"]) if "Overview" in wb.sheetnames else {}
        faculty = parse_faculty_sheet(wb["Faculty"], dept) if "Faculty" in wb.sheetnames else []
        courses = parse_courses_sheet(wb["Courses"]) if "Courses" in wb.sheetnames else []
        logins = parse_logins_sheet(wb["Portal Logins"], dept) if "Portal Logins" in wb.sheetnames else []

        campus_data["departments"][dept] = {
            "code": dept,
            "name": DEPT_NAMES.get(dept, dept),
            "overview": overview,
            "faculty": faculty,
            "courses": courses,
            "facultyCount": len(faculty),
            "courseCount": len(courses)
        }
        campus_data["allFacultyCount"] += len(faculty)
        campus_data["allCourseCount"] += len(courses)
        campus_data["logins"].extend(logins)

    json_path = os.path.join(OUTPUT_JSON_DIR, "campus_data.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(campus_data, f, indent=2)
    print(f"Saved parsed campus JSON to {json_path}")

    # Generate TypeScript export for frontend
    ts_path = os.path.join("d:\\mini project\\demo\\frontend\\src\\data\\campusData.ts")
    with open(ts_path, "w", encoding="utf-8") as f:
        f.write("// Generated from AURO Department Excel Data Workbooks\n\n")
        f.write("export const CAMPUS_DATA = ")
        f.write(json.dumps(campus_data, indent=2))
        f.write(";\n")
    print(f"Exported TypeScript data to {ts_path}")

if __name__ == "__main__":
    main()
