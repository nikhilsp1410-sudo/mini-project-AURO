"""
Extracts all 3,680 students from the Excel workbooks across CSE, ECE, MECH, CIVIL
and outputs a TypeScript data file `demo/frontend/src/data/studentsData.ts`
and JSON `demo/data/parsed/students.json` for frontend and backend use.
"""

import os
import json
import openpyxl

DATA_DIR = "d:/mini project/demo/data"
OUTPUT_TS = "d:/mini project/demo/frontend/src/data/studentsData.ts"
OUTPUT_JSON = "d:/mini project/demo/data/parsed/students.json"

def main():
    departments = ["CSE", "ECE", "MECH", "CIVIL"]
    all_students = []
    
    for dept in departments:
        fpath = os.path.join(DATA_DIR, f"AURO_{dept}_Department_Data_2026-27.xlsx")
        if not os.path.exists(fpath):
            print(f"File not found: {fpath}")
            continue
            
        wb = openpyxl.load_workbook(fpath, data_only=True)
        for year_num in [1, 2, 3, 4]:
            sheet_name = f"Year {year_num}"
            if sheet_name not in wb.sheetnames:
                continue
            ws = wb[sheet_name]
            
            for row in list(ws.iter_rows(values_only=True))[4:]:
                # [Roll No, USN, Student Name, Email, Lab Batch, Division, Password]
                if row and len(row) >= 6 and row[1] and row[2]:
                    div = str(row[5]).strip() if row[5] else ""
                    if div in ['A', 'B', 'C', 'D']:
                        usn = str(row[1]).strip()
                        roll_no = row[0]
                        name = str(row[2]).strip()
                        email = str(row[3]).strip() if len(row) > 3 and row[3] else f"{usn.lower()}@auro.edu"
                        lab_batch = str(row[4]).strip() if len(row) > 4 and row[4] else "Batch 1"
                        
                        student = {
                            "usn": usn,
                            "rollNo": roll_no,
                            "name": name,
                            "email": email,
                            "labBatch": lab_batch,
                            "division": div,
                            "year": year_num,
                            "department": dept,
                            "semester": f"Sem {year_num * 2 - 1}"
                        }
                        all_students.append(student)

    print(f"Total extracted students: {len(all_students)}")
    
    # Save JSON
    os.makedirs(os.path.dirname(OUTPUT_JSON), exist_ok=True)
    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(all_students, f, indent=2)
    print(f"Saved JSON to {OUTPUT_JSON}")
    
    # Save TypeScript
    dept_counts = {}
    for s in all_students:
        dept_counts[s["department"]] = dept_counts.get(s["department"], 0) + 1
    print("Department counts:", dept_counts)
    
    ts_content = f"""// Generated Student Directory Data across 4 Departments and strictly 4 Divisions (A, B, C, D)
// Total Students: {len(all_students)}

export interface StudentRecord {{
  usn: string;
  rollNo: number;
  name: string;
  email: string;
  labBatch: string;
  division: "A" | "B" | "C" | "D";
  year: 1 | 2 | 3 | 4;
  department: "CSE" | "ECE" | "MECH" | "CIVIL";
  semester: string;
}}

export const ALL_STUDENTS: StudentRecord[] = {json.dumps(all_students, indent=2)};
"""
    with open(OUTPUT_TS, "w", encoding="utf-8") as f:
        f.write(ts_content)
    print(f"Saved TypeScript to {OUTPUT_TS}")

if __name__ == "__main__":
    main()
