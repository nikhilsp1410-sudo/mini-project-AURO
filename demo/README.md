# AURO — Autonomous University Resource Orchestrator
### KLE Technological University • Dr. M. S. Sheshgiri Campus, Belagavi
**Academic Year 2026–27 (ODD Semester)**

AURO is an intelligent, multi-engine university resource orchestration system designed to automate timetable generation, manage campus-wide academic facilities, prevent and resolve scheduling collisions, and provide specialized workflows for administrators, department heads, faculty members, and students.

---

## 🌟 Key Architecture & Latest Enhancements

### 1. Priority-Based Autonomous Allocation Engine (No HOD Bottlenecks)
- **Elimination of Manual Approval Delays**: Faculty no longer wait for manual HOD click approvals for classrooms or laboratory bookings.
- **Weighted Priority Rules**:
  - **CRITICAL (Weight: 100)**: CIE Continuous Internal Evaluations, Practical Lab Assessments, University Examinations *(Preemptive clearance)*
  - **HIGH (Weight: 85)**: Scheduled Curriculum Practical Labs, Heavy GPU / HPC Computation Sessions *(Academic primary clearance)*
  - **MEDIUM (Weight: 60)**: Compensatory / Remedial Lectures, Doubt Clearing Sessions *(Headroom clearance)*
  - **LOW (Weight: 30)**: Student Technical Clubs, Guest Seminars, Hackathons *(Auxiliary clearance)*
- **Automated Collision & Preemption Engine**: Compares requested facility, date, and time slot against campus schedules. If clear, slot is instantly **Auto-Approved** with a priority audit resolution.
- **Continuous Executive Reporting**: The HOD dashboard receives real-time live sync logs and an executive activity audit of every reservation.

### 2. Complete HOD Student & Faculty Directory Access
- **Full Student Directory**: HODs have direct visibility into all enrolled students across their entire department:
  - **Years 1 to 4** (Semesters 1, 3, 5, 7)
  - **Strictly 4 Divisions** (A, B, C, D) with exactly ~57-58 students per division (920 students per department; 3,680 campus-wide)
  - **Search & Filter**: Search by Name, USN, Roll Number, or Email; filter by Academic Year and Division.
  - **Student Details**: Roll No, USN, Full Name, Email, Semester, Division, Lab Batch, Academic Standing.
- **Faculty Directory**: Complete roster of all 32 department faculty members with Cabin/Office, Designation, Max Weekly Load Cap, Specialization, Email, and Assigned Courses.

### 3. Local MongoDB Local Setup (`auro_db`)
- Fully integrated with local MongoDB instance running at `mongodb://localhost:27017/auro_db`.
- **Seeded Collections**:
  - `users`: 10 core accounts (Admin, HODs for CSE/ECE/MECH/CIVIL, Faculty, Students) with bcrypt-hashed credentials.
  - `departments`: CSE, ECE, MECH, CIVIL with infrastructure snapshots.
  - `faculty`: 128 full-time faculty records with cabin allocations and workloads.
  - `courses`: 76 active curriculum courses.
  - `students`: **3,680 students** across 4 departments, 4 academic years, and strictly 4 divisions (A-D) with unique USNs and indexes.
  - `bookings`: Priority-based booking records with auto-approval audit resolutions.

### 4. Official Academic Timetable Across All 4 Years
- Multi-Year and Multi-Division Viewer in HOD Portal and Timetable Management:
  - **Year 1 (Semester 1)**: Divisions A, B, C, D
  - **Year 2 (Semester 3)**: Divisions A, B, C, D
  - **Year 3 (Semester 5)**: Divisions A, B, C, D *(Featuring official KLE Tech CSE tentative timetable: Div A in Step Hall, Div B in MB-204, Div C in MB-208, Div D in AI Room)*
  - **Year 4 (Semester 7)**: Divisions A, B, C, D

---

## 🚀 Quick Start Guide

### Prerequisites
- **Node.js** (v18+) & **npm**
- **Python** (v3.10+)
- **MongoDB** (Local Windows service running on `localhost:27017`)

---

### Step 1: Verify & Seed Local MongoDB

Ensure the local MongoDB service is running on your machine:
```powershell
# Check MongoDB Windows service status
Get-Service MongoDB
```

To re-seed or verify the database collections at any time:
```powershell
# From the project root
python "d:\mini project\demo\scripts\seed_local_mongodb.py"
```
*Output: Connected to `mongodb://localhost:27017/auro_db` and seeded 3,680 students, 128 faculty, 76 courses, and priority bookings.*

---

### Step 2: Start the FastAPI Backend

```powershell
# Navigate to the backend directory
cd "d:\mini project\demo\backend"

# Activate your virtual environment (if present) or run using python
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

The Backend Swagger API documentation will be accessible at: **`http://localhost:8000/docs`**  
Key Endpoints:
- `/api/v1/students` — Query 3,680 students by department, year, division, and search text.
- `/api/v1/bookings` — Priority-based autonomous booking creation and collision checks.
- `/api/v1/bookings/hod-report/{department}` — Executive allocation & activity report for HOD.

---

### Step 3: Start the Frontend Application

```powershell
# Navigate to the frontend directory
cd "d:\mini project\demo\frontend"

# Start the Vite development server
npm run dev
```

The application will be live at: **`http://localhost:5173`**  
*(To verify production build, run `npm run build` — compiles with 0 errors).*

---

## 🔑 Demo Login Credentials & Portal Workflows

The login screen features **1-Click Quick Login** buttons for all primary roles:

| Role | Name | Email | Password | What You Will See |
|---|---|---|---|---|
| **Admin (Dean Academics)** | Dr. Praveen A. Ghorpade | `admin@auro.edu` | `admin123` | **Complete Campus-Wide Access**: Full institutional oversight across all 4 departments (CSE, ECE, MECH, CIVIL). Complete access to the **University Student Master Directory** (all 3,680 students across campus, Years 1–4, Divisions A–D with multi-dept filters, search, and CSV export) and **University Faculty Master Directory** (all 128 faculty across campus), plus cross-department conflict engine and audit logs. |
| **HOD (CSE)** | Dr. Rajashri Khanai | `hod.cse@auro.edu` | `admin123` | **Strict Department Isolation**: Strictly locked to CSE data only. Full access to all 920 CSE students (Years 1–4, Div A–D) and 32 CSE faculty members. Zero access to ECE/MECH/CIVIL records. Features official all-year timetables and the **Executive Allocation Report** (autonomous priority clearances with 0% conflict rate). |
| **HOD (ECE)** | Dr. Suresh R. Hebbar | `hod.ece@auro.edu` | `ecehod123` | **Strict Department Isolation**: Strictly locked to ECE data only. Full access to all 920 ECE students (Years 1–4, Div A–D) and 32 ECE faculty members. |
| **HOD (MECH)** | Dr. Anand V. Desai | `hod.mech@auro.edu` | `mechhod123` | **Strict Department Isolation**: Strictly locked to Mechanical data only. Full access to all 920 MECH students (Years 1–4, Div A–D) and 32 MECH faculty members. |
| **HOD (CIVIL)** | Dr. Meena S. Joshi | `hod.civil@auro.edu` | `civilhod123` | **Strict Department Isolation**: Strictly locked to Civil data only. Full access to all 920 CIVIL students (Years 1–4, Div A–D) and 32 CIVIL faculty members. |
| **Lecturer / Faculty** | Dr. Salma Shahapur | `salma@auro.edu` | `faculty123` | **Priority-Based Booking System**: Select priority tier (Critical: 100, High: 85, Medium: 60, Low: 30) for instant auto-approval with zero collision delay. |
| **Lecturer / Faculty** | Prof. Amey Muchandi | `amey@auro.edu` | `faculty123` | **Priority-Based Booking System**: Embedded systems IoT lab reservations with instant collision check. |
| **Student (CSE Div A)** | Rohan Deshmukh | `student.a@auro.edu` | `student123` | **Student Notification Center**: Live alerts for extra classes, practicals, CIE exams, plus today's class schedule for Step Hall Div A. |
| **Student (CSE Div D)** | Pooja Hegde | `student.d@auro.edu` | `student123` | **Student Notification Center**: AI Specialization Track alerts, plus AI Room Div D timetable. |

---

## 📁 Project Directory Structure

```
d:\mini project\demo\
├── backend\                    # FastAPI Async REST API
│   ├── app\
│   │   ├── api\routes\         # students.py, bookings.py, schedules.py, auth.py, etc.
│   │   ├── core\config.py      # MongoDB mongodb://localhost:27017/auro_db
│   │   ├── db\database.py      # Async motor client & session management
│   │   └── main.py             # FastAPI entrypoint
├── frontend\                   # React 18 + TypeScript + Vite + Tailwind CSS
│   ├── src\
│   │   ├── data\
│   │   │   ├── studentsData.ts # Typed student directory (3,680 records across A-D)
│   │   │   ├── students.json   # High-performance static dataset
│   │   │   ├── campusData.ts   # Department metadata & faculty rosters
│   │   │   ├── timetableData.ts# KLE Tech Sem V official timetables
│   │   │   └── allTimetables.ts# Multi-year master schedules (Years 1-4, Divs A-D)
│   │   ├── pages\
│   │   │   ├── HODDashboardPage.tsx       # Student Directory + Executive Priority Reports
│   │   │   ├── FacultyBookingPage.tsx     # Priority-Based Auto-Allocation Engine
│   │   │   ├── StudentDashboardPage.tsx   # Real-time Notification Center & Schedule
│   │   │   ├── TimetableManagementPage.tsx# Multi-Year Academic Timetable Matrix
│   │   │   └── AdminDashboardPage.tsx     # University-Wide Executive Overview
├── data\                       # Ground-truth Department Excel Workbooks (Strictly 4 Divisions A-D)
│   ├── AURO_CSE_Department_Data_2026-27.xlsx
│   ├── AURO_ECE_Department_Data_2026-27.xlsx
│   ├── AURO_MECH_Department_Data_2026-27.xlsx
│   ├── AURO_CIVIL_Department_Data_2026-27.xlsx
│   └── AURO_Master_Campus_Data_2026-27.xlsx
└── scripts\                    # Data Processing & Database Seeding
    ├── extract_all_students.py # Extracts all 3,680 students to JSON & TypeScript
    ├── seed_local_mongodb.py   # Populates local MongoDB auro_db
    └── update_to_4_divisions.py# Enforces strict 4-division structure across Excel sheets
```

---

## 🛡️ Conflict Prevention & Priority Engine Rules

1. **Collision Check**: Evaluates requested room, date, and time slot against official recurring timetables and existing faculty reservations.
2. **Priority Preemption**: A `CRITICAL` (100) booking (e.g. End-Sem Practical Assessment or University Exam) automatically takes precedence over lower-weight bookings, marking lower ones for automated rescheduling.
3. **No Approval Gatekeeper**: Faculty receive instant confirmation of their allocation (`Auto-Approved (Priority Clearance)`).
4. **HOD Executive Governance**: The HOD retains continuous oversight through the **Executive Activity & Allocation Report**, complete with priority distributions, facility utilization metrics, and one-click CSV audit export.
