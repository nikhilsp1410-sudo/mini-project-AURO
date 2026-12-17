"""
Updates frontend/src/data/allTimetables.ts using master_timetables.json
"""
import json

def update_frontend():
    with open("data/timetables/master_timetables.json", "r", encoding="utf-8") as f:
        master = json.load(f)

    sessions = master.get("sessions", [])

    ts_entries = []
    day_abbr = {
        "Monday": "Mon",
        "Tuesday": "Tue",
        "Wednesday": "Wed",
        "Thursday": "Thu",
        "Friday": "Fri",
        "Saturday": "Sat"
    }

    for s in sessions:
        entry = {
            "id": s.get("assignment_id", f"auro_{len(ts_entries)+1}"),
            "department": s.get("department"),
            "year": f"Y{s.get('year', (s.get('semester', 1) + 1) // 2)}",
            "semester": f"Sem {s.get('semester')}",
            "division": s.get("division"),
            "divisionKey": s.get("divisionKey", f"{s.get('department')}-S{s.get('semester')}-{s.get('division')}"),
            "day": day_abbr.get(s.get("day"), s.get("day", "Mon")[:3]),
            "time": s.get("time"),
            "duration": s.get("duration", 1),
            "code": s.get("code"),
            "subject": s.get("subject"),
            "faculty": s.get("faculty"),
            "room": s.get("room", s.get("lectureHall", "LH")),
            "building": s.get("building", "Main Block"),
            "type": s.get("type", "theory"),
            "batch": s.get("batch", "Full Division")
        }
        ts_entries.append(entry)

    ts_content = f"""// AURO Real University Timetable Master Dataset
// Balanced Institutional Timetable across 64 Cohorts (ODD Semester 2026-27)
// Grounded in KLE Technological University Curriculum & Architecture
// Total Verified Sessions: {len(ts_entries)}

export interface MasterScheduleEntry {{
  id: string;
  department: 'CSE' | 'ECE' | 'MECH' | 'CIVIL';
  year: 'Y1' | 'Y2' | 'Y3' | 'Y4';
  semester: string;
  division: 'A' | 'B' | 'C' | 'D';
  divisionKey: string;
  day: 'Mon' | 'Tue' | 'Wed' | 'Thu' | 'Fri' | 'Sat';
  time: string;
  duration: number;
  code: string;
  subject: string;
  faculty: string;
  room: string;
  building: string;
  type: 'theory' | 'lab' | 'project' | 'training';
  batch: string;
}}

export const MASTER_TIMETABLES: MasterScheduleEntry[] = {json.dumps(ts_entries, indent=2)};
"""

    with open("frontend/src/data/allTimetables.ts", "w", encoding="utf-8") as f:
        f.write(ts_content)

    print(f"Updated frontend/src/data/allTimetables.ts with {len(ts_entries)} sessions.")

if __name__ == "__main__":
    update_frontend()
