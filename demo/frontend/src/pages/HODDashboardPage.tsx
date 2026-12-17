import React, { useState, useMemo, useEffect } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "@/context/AuthContext";
import { api } from "@/services/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { 
  Building, Users, FlaskConical, CheckCircle2, 
  Clock, BookOpen, Calendar, ArrowUpRight, Sparkles,
  GraduationCap, Search, FileText, ShieldCheck, Download, 
  SlidersHorizontal, BarChart3, AlertCircle, ChevronLeft, ChevronRight
} from "lucide-react";
import { CAMPUS_DATA } from "@/data/campusData";
import { ALL_STUDENTS, StudentRecord } from "@/data/studentsData";
import { MASTER_TIMETABLES, MasterScheduleEntry } from "@/data/allTimetables";
import { KLE_TIMETABLE_ENTRIES } from "@/data/timetableData";

interface ExecutiveBookingRecord {
  id: string;
  facultyName: string;
  facultyEmail: string;
  facility: string;
  date: string;
  timeSlot: string;
  course: string;
  division: "A" | "B" | "C" | "D";
  batch: string;
  purpose: string;
  priority: "CRITICAL" | "HIGH" | "MEDIUM" | "LOW";
  priorityScore: number;
  status: "Auto-Approved" | "Preempted" | "Rescheduled";
  systemResolution: string;
  timestamp: string;
}

const INITIAL_EXECUTIVE_BOOKINGS: ExecutiveBookingRecord[] = [
  {
    id: "BK-CSE-101",
    facultyName: "Dr. Salma Shahapur",
    facultyEmail: "salma@auro.edu",
    facility: "Data Science & AI Lab (A-2)",
    date: "2026-11-27",
    timeSlot: "01:30 - 03:30 (2-Hr Lab Block)",
    course: "26ECSP309 - Deep Learning Lab",
    division: "A",
    batch: "Batch 1",
    purpose: "PyTorch Model Training Practical Assessment",
    priority: "CRITICAL",
    priorityScore: 100,
    status: "Auto-Approved",
    systemResolution: "Autonomous priority match (Weight: 100). Cleared via assessment preemption rules without conflict.",
    timestamp: "2026-11-24 10:15 AM",
  },
  {
    id: "BK-CSE-102",
    facultyName: "Prof. Amey Muchandi",
    facultyEmail: "amey@auro.edu",
    facility: "Networks & OS Lab (A-3)",
    date: "2026-11-28",
    timeSlot: "11:30 - 12:30",
    course: "26ECSC313 - Embedded Systems",
    division: "B",
    batch: "Full Division",
    purpose: "ARM Cortex Real-Time Interfacing Demo",
    priority: "HIGH",
    priorityScore: 85,
    status: "Auto-Approved",
    systemResolution: "Approved via academic slot priority rule. Zero schedule collision detected across Block A.",
    timestamp: "2026-11-24 11:30 AM",
  },
  {
    id: "BK-CSE-103",
    facultyName: "Dr. Santosh Pattar",
    facultyEmail: "santosh.pattar@auro.edu",
    facility: "Cloud Computing Lab (A-4)",
    date: "2026-11-29",
    timeSlot: "01:30 - 05:30 (4-Hr Continuous)",
    course: "26ECSE346 - AI Assisted Soft. Dev. Lab",
    division: "C",
    batch: "Batch 2",
    purpose: "Capstone Sprint Review & Model Deployment",
    priority: "HIGH",
    priorityScore: 85,
    status: "Auto-Approved",
    systemResolution: "High academic weight. Continuous computation block reserved.",
    timestamp: "2026-11-24 02:45 PM",
  },
  {
    id: "BK-CSE-104",
    facultyName: "Prof. U. V. Somanatti",
    facultyEmail: "somanatti@auro.edu",
    facility: "Step Hall (Block A)",
    date: "2026-11-30",
    timeSlot: "08:00 - 09:00",
    course: "25ECSC304 - Cryptography & Network Security",
    division: "A",
    batch: "Full Division",
    purpose: "Remedial Lecture & TLS Handshake Walkthrough",
    priority: "MEDIUM",
    priorityScore: 60,
    status: "Auto-Approved",
    systemResolution: "Approved during early morning remedial headroom window.",
    timestamp: "2026-11-24 04:10 PM",
  },
  {
    id: "BK-CSE-105",
    facultyName: "Prof. Anita Dixit",
    facultyEmail: "anita.dixit@auro.edu",
    facility: "MB204 (Block A)",
    date: "2026-12-01",
    timeSlot: "03:30 - 04:30",
    course: "26ECSC315 - Machine Learning Operations",
    division: "D",
    batch: "Div D",
    purpose: "ACM Student Chapter Technical Talk",
    priority: "LOW",
    priorityScore: 30,
    status: "Auto-Approved",
    systemResolution: "Cleared into open technical seminar slot.",
    timestamp: "2026-11-24 05:00 PM",
  },
];

export default function HODDashboardPage() {
  const { user } = useAuth();
  const deptCode = (user?.department as "CSE" | "ECE" | "MECH" | "CIVIL") || "CSE";
  const dept = CAMPUS_DATA.departments?.[deptCode] || CAMPUS_DATA.departments?.CSE;

  const [activeTab, setActiveTab] = useState<"overview" | "timetables" | "reports" | "students" | "faculty" | "courses">("overview");
  const [executiveBookings, setExecutiveBookings] = useState<ExecutiveBookingRecord[]>(INITIAL_EXECUTIVE_BOOKINGS);
  const [mongoStudents, setMongoStudents] = useState<StudentRecord[]>(() =>
    ALL_STUDENTS.filter((s) => s.department === deptCode)
  );
  const [priorityFilter, setPriorityFilter] = useState<"ALL" | "CRITICAL" | "HIGH" | "MEDIUM" | "LOW">("ALL");

  useEffect(() => {
    api.getHodReport(deptCode)
      .then((res) => {
        if (res && Array.isArray(res.bookings)) {
          setExecutiveBookings(
            res.bookings.map((b: any) => ({
              id: b.booking_id,
              facultyName: b.faculty_name,
              facultyEmail: b.faculty_email || "",
              facility: b.facility,
              date: b.date,
              timeSlot: b.time_slot,
              course: b.course,
              division: (b.division || "A") as "A" | "B" | "C" | "D",
              batch: b.batch || "Batch 1",
              purpose: b.purpose,
              priority: b.priority,
              priorityScore: b.priority_score,
              status: b.status,
              systemResolution: b.system_resolution,
              timestamp: b.created_at ? new Date(b.created_at).toLocaleString() : "",
            }))
          );
        }
      })
      .catch(() => {});

    api.getStudents({ department: deptCode, limit: 1000 })
      .then((res) => {
        if (res?.students && res.students.length > 0) {
          setMongoStudents(
            res.students.map((s: any) => ({
              usn: s.usn,
              rollNo: s.roll_no,
              name: s.name,
              email: s.email,
              labBatch: s.lab_batch,
              division: s.division,
              year: s.year,
              department: s.department,
              semester: `Sem ${s.year * 2 - 1}`,
            }))
          );
        }
      })
      .catch(() => {});
  }, [deptCode]);

  // Timetable State in HOD Portal
  const [selectedYear, setSelectedYear] = useState<"Y1" | "Y2" | "Y3" | "Y4">("Y3");
  const [selectedDiv, setSelectedDiv] = useState<"A" | "B" | "C" | "D">("A");

  // Student Directory State
  const [studentYearFilter, setStudentYearFilter] = useState<number | "ALL">("ALL");
  const [studentDivFilter, setStudentDivFilter] = useState<string | "ALL">("ALL");
  const [studentSearch, setStudentSearch] = useState<string>("");
  const [studentPage, setStudentPage] = useState<number>(1);
  const studentsPerPage = 25;

  const yearSemLabels: Record<string, { sem: string; label: string }> = {
    Y1: { sem: "Semester 1", label: "1st Year (B.E.)" },
    Y2: { sem: "Semester 3", label: "2nd Year (B.E.)" },
    Y3: { sem: "Semester 5", label: "3rd Year (B.E.)" },
    Y4: { sem: "Semester 7", label: "4th Year (B.E.)" },
  };

  const snapshot = dept?.overview?.snapshot || {};

  // Timetable Entries for chosen Year and Division
  const getCohortEntries = () => {
    if (deptCode === "CSE" && selectedYear === "Y3") {
      return KLE_TIMETABLE_ENTRIES.filter(e => e.division === selectedDiv);
    }
    const entries = (MASTER_TIMETABLES as MasterScheduleEntry[]).filter(
      e => e.department === deptCode && e.year === selectedYear && e.division === selectedDiv
    );
    return entries.map(e => ({
      id: e.id,
      day: e.day,
      time: e.time,
      duration: e.duration,
      code: e.code,
      subject: e.subject,
      faculty: e.faculty,
      room: e.room,
      building: e.building,
      type: e.type,
      batch: e.batch,
      division: e.division,
    }));
  };

  const timetableEntries = getCohortEntries();
  const days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];

  // Filtered Students for this Department (fetched from MongoDB)
  const deptStudents = useMemo(() => {
    return mongoStudents.filter(s => s.department === deptCode);
  }, [mongoStudents, deptCode]);

  const filteredStudents = useMemo(() => {
    return deptStudents.filter(s => {
      if (studentYearFilter !== "ALL" && s.year !== studentYearFilter) return false;
      if (studentDivFilter !== "ALL" && s.division !== studentDivFilter) return false;
      if (studentSearch.trim()) {
        const q = studentSearch.toLowerCase();
        const match = 
          s.name.toLowerCase().includes(q) ||
          s.usn.toLowerCase().includes(q) ||
          String(s.rollNo).includes(q) ||
          s.email.toLowerCase().includes(q);
        if (!match) return false;
      }
      return true;
    });
  }, [deptStudents, studentYearFilter, studentDivFilter, studentSearch]);

  const totalPages = Math.ceil(filteredStudents.length / studentsPerPage) || 1;
  const paginatedStudents = useMemo(() => {
    const start = (studentPage - 1) * studentsPerPage;
    return filteredStudents.slice(start, start + studentsPerPage);
  }, [filteredStudents, studentPage]);

  // Filtered Executive Bookings
  const filteredBookings = useMemo(() => {
    if (priorityFilter === "ALL") return executiveBookings;
    return executiveBookings.filter(b => b.priority === priorityFilter);
  }, [executiveBookings, priorityFilter]);

  const handleExportCSV = () => {
    const headers = ["Booking ID", "Faculty", "Facility", "Date", "Time Slot", "Course", "Division", "Priority", "Score", "Status", "Resolution"];
    const rows = filteredBookings.map(b => [
      b.id,
      `"${b.facultyName}"`,
      `"${b.facility}"`,
      b.date,
      `"${b.timeSlot}"`,
      `"${b.course}"`,
      b.division,
      b.priority,
      b.priorityScore,
      b.status,
      `"${b.systemResolution}"`
    ]);
    const csvContent = "data:text/csv;charset=utf-8," + [headers.join(","), ...rows.map(e => e.join(","))].join("\n");
    const encodedUri = encodeURI(csvContent);
    const link = document.createElement("a");
    link.setAttribute("href", encodedUri);
    link.setAttribute("download", `AURO_${deptCode}_Executive_Allocation_Report.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  return (
    <div className="space-y-6">
      {/* HOD Header Banner */}
      <div className="bg-white p-6 rounded-xl border shadow-sm flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <span className="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-red-100 text-red-800">
              Department Governance
            </span>
            <span className="text-xs text-slate-500">• Head of Department Authority Portal</span>
          </div>
          <h1 className="text-2xl font-bold text-slate-900 mt-1">
            Department of {dept?.name || "Computer Science & Engineering"}
          </h1>
          <p className="text-slate-600 text-sm mt-0.5">
            Academic Operations, Priority Allocations & Department Data Intelligence • Odd Sem 2026-27
          </p>
        </div>

        <div className="flex items-center gap-4 bg-slate-50 p-3 rounded-xl border">
          <div>
            <div className="text-xs text-slate-500 font-medium">Department</div>
            <div className="text-lg font-mono font-bold text-slate-900">{deptCode}</div>
          </div>
          <div className="h-8 w-px bg-slate-200" />
          <div className="text-right">
            <div className="text-xs text-slate-500 font-medium">Head of Department</div>
            <div className="text-sm font-bold text-red-800">{user?.full_name || "Dr. Rajashri Khanai"}</div>
          </div>
        </div>
      </div>

      {/* Strict Department Isolation Notice */}
      <div className="bg-slate-50 border border-slate-200 px-4 py-2.5 rounded-lg flex items-center justify-between text-xs text-slate-700">
        <div className="flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-blue-600"></span>
          <span className="font-semibold text-slate-900">Department Isolation Policy Active:</span>
          <span>Access is strictly locked to {deptCode} students ({deptStudents.length}) and faculty ({dept?.faculty?.length || 32}). Cross-department records are restricted to Dean of Academics (Admin).</span>
        </div>
        <span className="font-mono text-[11px] bg-white px-2 py-0.5 rounded border text-slate-600 font-bold">
          Scope: {deptCode}_ONLY
        </span>
      </div>

      {/* Autonomous System Banner */}
      <div className="bg-gradient-to-r from-emerald-50 via-teal-50 to-blue-50 border border-emerald-200 p-4 rounded-xl flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-full bg-emerald-600 text-white flex items-center justify-center shrink-0">
            <ShieldCheck className="h-5 w-5" />
          </div>
          <div>
            <div className="text-sm font-bold text-emerald-950 flex items-center gap-2">
              Autonomous Priority-Based Allocation Active
              <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-600 text-white uppercase tracking-wider">
                Real-Time Engine
              </span>
            </div>
            <p className="text-xs text-emerald-800 mt-0.5">
              Faculty bookings are automatically cleared and collision-prevented via academic priority weighting (Critical: 100, High: 85, Medium: 60, Low: 30). Manual HOD sign-offs are eliminated; continuous executive activity reports are generated below.
            </p>
          </div>
        </div>
        <div className="hidden lg:flex items-center gap-2 text-xs font-semibold text-emerald-900 bg-white/80 px-3 py-1.5 rounded-lg border border-emerald-200">
          <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span>
          Conflict Rate: 0.0%
        </div>
      </div>

      {/* Metric Cards (Department-Specific) */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card className="p-4 border bg-white">
          <div className="flex items-center justify-between">
            <div>
              <span className="text-xs font-medium text-slate-500 uppercase">Enrolled Students</span>
              <div className="text-2xl font-bold text-slate-900 mt-1">{deptStudents.length}</div>
              <span className="text-xs text-slate-500 mt-1">4 Years • 4 Divisions (A-D)</span>
            </div>
            <div className="w-10 h-10 rounded-lg bg-indigo-50 text-indigo-600 flex items-center justify-center">
              <GraduationCap className="h-5 w-5" />
            </div>
          </div>
        </Card>

        <Card className="p-4 border bg-white">
          <div className="flex items-center justify-between">
            <div>
              <span className="text-xs font-medium text-slate-500 uppercase">Assigned Faculty</span>
              <div className="text-2xl font-bold text-slate-900 mt-1">{dept?.faculty?.length || 32}</div>
              <span className="text-xs text-slate-500 mt-1">Full-time Faculty ({deptCode})</span>
            </div>
            <div className="w-10 h-10 rounded-lg bg-blue-50 text-blue-600 flex items-center justify-center">
              <Users className="h-5 w-5" />
            </div>
          </div>
        </Card>

        <Card className="p-4 border bg-white">
          <div className="flex items-center justify-between">
            <div>
              <span className="text-xs font-medium text-slate-500 uppercase">Auto-Allocated Slots</span>
              <div className="text-2xl font-bold text-slate-900 mt-1">{executiveBookings.length}</div>
              <span className="text-xs text-emerald-600 font-semibold mt-1">100% Collision-Free</span>
            </div>
            <div className="w-10 h-10 rounded-lg bg-emerald-50 text-emerald-600 flex items-center justify-center">
              <CheckCircle2 className="h-5 w-5" />
            </div>
          </div>
        </Card>

        <Card className="p-4 border bg-white">
          <div className="flex items-center justify-between">
            <div>
              <span className="text-xs font-medium text-slate-500 uppercase">Department Capacity</span>
              <div className="text-2xl font-bold text-slate-900 mt-1">{snapshot["Classrooms"] || "12 Classes"}</div>
              <span className="text-xs text-slate-500 mt-1">6 Specialized Labs</span>
            </div>
            <div className="w-10 h-10 rounded-lg bg-red-50 text-red-600 flex items-center justify-center">
              <Building className="h-5 w-5" />
            </div>
          </div>
        </Card>
      </div>

      {/* Navigation Tabs */}
      <div className="flex flex-wrap border-b gap-2 text-sm">
        <button
          onClick={() => setActiveTab("overview")}
          className={`pb-2.5 px-4 font-semibold border-b-2 transition cursor-pointer ${
            activeTab === "overview"
              ? "border-red-700 text-red-700"
              : "border-transparent text-slate-500 hover:text-slate-800"
          }`}
        >
          Department Overview
        </button>

        <button
          onClick={() => setActiveTab("reports")}
          className={`pb-2.5 px-4 font-semibold border-b-2 transition cursor-pointer flex items-center gap-1.5 ${
            activeTab === "reports"
              ? "border-red-700 text-red-700"
              : "border-transparent text-slate-500 hover:text-slate-800"
          }`}
        >
          <BarChart3 className="h-4 w-4" />
          Executive Allocation Report
          <span className="bg-emerald-100 text-emerald-800 text-[10px] px-2 py-0.5 rounded-full font-bold">
            Auto
          </span>
        </button>

        <button
          onClick={() => setActiveTab("students")}
          className={`pb-2.5 px-4 font-semibold border-b-2 transition cursor-pointer flex items-center gap-1.5 ${
            activeTab === "students"
              ? "border-red-700 text-red-700"
              : "border-transparent text-slate-500 hover:text-slate-800"
          }`}
        >
          <GraduationCap className="h-4 w-4" />
          Student Directory ({deptStudents.length})
        </button>

        <button
          onClick={() => setActiveTab("faculty")}
          className={`pb-2.5 px-4 font-semibold border-b-2 transition cursor-pointer flex items-center gap-1.5 ${
            activeTab === "faculty"
              ? "border-red-700 text-red-700"
              : "border-transparent text-slate-500 hover:text-slate-800"
          }`}
        >
          <Users className="h-4 w-4" />
          Faculty Directory ({dept?.faculty?.length || 0})
        </button>

        <button
          onClick={() => setActiveTab("timetables")}
          className={`pb-2.5 px-4 font-semibold border-b-2 transition cursor-pointer flex items-center gap-1.5 ${
            activeTab === "timetables"
              ? "border-red-700 text-red-700"
              : "border-transparent text-slate-500 hover:text-slate-800"
          }`}
        >
          <Calendar className="h-4 w-4" />
          Academic Timetables (All Years)
        </button>

        <button
          onClick={() => setActiveTab("courses")}
          className={`pb-2.5 px-4 font-semibold border-b-2 transition cursor-pointer ${
            activeTab === "courses"
              ? "border-red-700 text-red-700"
              : "border-transparent text-slate-500 hover:text-slate-800"
          }`}
        >
          Curriculum Courses ({dept?.courses?.length || 0})
        </button>
      </div>

      {/* ================= Tab 1: Overview ================= */}
      {activeTab === "overview" && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <Card className="border shadow-sm bg-white">
            <CardHeader className="border-b pb-3">
              <CardTitle className="text-base font-bold text-slate-900">Department Infrastructure Snapshot</CardTitle>
            </CardHeader>
            <CardContent className="p-4 space-y-3 text-sm">
              {Object.entries(snapshot).map(([k, v]) => (
                <div key={k} className="flex justify-between py-1.5 border-b border-slate-100 last:border-0">
                  <span className="font-medium text-slate-600 text-xs">{k}</span>
                  <span className="font-semibold text-slate-900 text-xs text-right max-w-xs">{String(v)}</span>
                </div>
              ))}
            </CardContent>
          </Card>

          <Card className="border shadow-sm bg-white">
            <CardHeader className="border-b pb-3">
              <CardTitle className="text-base font-bold text-slate-900">Specialized Laboratories</CardTitle>
            </CardHeader>
            <CardContent className="p-4 space-y-2.5">
              {(snapshot["Specialized Labs"] ? snapshot["Specialized Labs"].split(";") : [
                "Systems Programming Lab",
                "Data Science & AI Lab",
                "Networks & OS Lab",
                "Cloud Computing Lab",
                "Web Technologies Lab",
                "High Performance Computing Lab"
              ]).map((lab: string, i: number) => (
                <div key={i} className="flex items-center gap-3 p-2.5 rounded-lg border bg-slate-50/50">
                  <FlaskConical className="h-4 w-4 text-red-700 shrink-0" />
                  <div className="flex-1 text-xs font-semibold text-slate-800">{lab.trim()}</div>
                  <span className="text-[10px] font-mono px-2 py-0.5 bg-white border rounded text-slate-600">
                    60 Workstations • GPU Enabled
                  </span>
                </div>
              ))}
            </CardContent>
          </Card>

          <Card className="border shadow-sm bg-white lg:col-span-2">
            <CardHeader className="border-b pb-3">
              <CardTitle className="text-base font-bold text-slate-900">
                Department Cohort & Division Architecture (Strictly 4 Divisions A-D)
              </CardTitle>
            </CardHeader>
            <CardContent className="p-4">
              <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                {[1, 2, 3, 4].map(y => {
                  const count = deptStudents.filter(s => s.year === y).length;
                  return (
                    <div key={y} className="p-3 border rounded-xl bg-slate-50">
                      <div className="font-bold text-sm text-slate-900">Year {y} (B.E.)</div>
                      <div className="text-xs text-slate-500">{yearSemLabels[`Y${y}`]?.sem}</div>
                      <div className="text-lg font-bold text-red-800 mt-2">{count} Students</div>
                      <div className="text-[11px] text-slate-600 mt-1">4 Divisions (A, B, C, D)</div>
                      <div className="flex gap-1 mt-2">
                        {['A', 'B', 'C', 'D'].map(d => (
                          <span key={d} className="px-2 py-0.5 bg-white border rounded text-[10px] font-mono font-bold text-slate-700">
                            Div {d}
                          </span>
                        ))}
                      </div>
                    </div>
                  );
                })}
              </div>
            </CardContent>
          </Card>
        </div>
      )}

      {/* ================= Tab 2: Executive Allocation Report ================= */}
      {activeTab === "reports" && (
        <div className="space-y-4">
          <Card className="border shadow-sm bg-white">
            <CardHeader className="border-b pb-3 flex flex-col md:flex-row md:items-center justify-between gap-3">
              <div>
                <CardTitle className="text-base font-bold text-slate-900 flex items-center gap-2">
                  <BarChart3 className="h-5 w-5 text-red-700" />
                  Executive Resource Allocation & Activity Report
                </CardTitle>
                <p className="text-xs text-slate-500 mt-0.5">
                  Real-time audit log of all automated allocations across {deptCode} classrooms & laboratories.
                </p>
              </div>

              <div className="flex items-center gap-2">
                <button
                  onClick={handleExportCSV}
                  className="flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium border rounded-lg bg-white hover:bg-slate-50 text-slate-700 shadow-sm transition"
                >
                  <Download className="h-3.5 w-3.5" /> Export Audit (.CSV)
                </button>
              </div>
            </CardHeader>

            {/* Priority Weight Breakdown Pills */}
            <div className="p-4 border-b bg-slate-50/50 flex flex-wrap items-center justify-between gap-3">
              <div className="flex flex-wrap items-center gap-2">
                <span className="text-xs font-semibold text-slate-700 flex items-center gap-1">
                  <SlidersHorizontal className="h-3.5 w-3.5 text-slate-500" /> Filter by Priority:
                </span>
                {(["ALL", "CRITICAL", "HIGH", "MEDIUM", "LOW"] as const).map(p => (
                  <button
                    key={p}
                    onClick={() => setPriorityFilter(p)}
                    className={`px-3 py-1 rounded-full text-xs font-semibold transition ${
                      priorityFilter === p
                        ? "bg-slate-900 text-white shadow-xs"
                        : "bg-white border text-slate-600 hover:bg-slate-100"
                    }`}
                  >
                    {p === "ALL" ? "All Priorities" : p}
                    {p === "CRITICAL" && " (100)"}
                    {p === "HIGH" && " (85)"}
                    {p === "MEDIUM" && " (60)"}
                    {p === "LOW" && " (30)"}
                  </button>
                ))}
              </div>

              <div className="text-xs text-slate-500">
                Showing <span className="font-bold text-slate-900">{filteredBookings.length}</span> allocations
              </div>
            </div>

            <CardContent className="p-0">
              <Table>
                <TableHeader>
                  <TableRow className="bg-slate-50">
                    <TableHead className="font-semibold text-xs">Booking ID</TableHead>
                    <TableHead className="font-semibold text-xs">Faculty Member</TableHead>
                    <TableHead className="font-semibold text-xs">Facility & Date/Time</TableHead>
                    <TableHead className="font-semibold text-xs">Course & Cohort</TableHead>
                    <TableHead className="font-semibold text-xs">Priority Weight</TableHead>
                    <TableHead className="font-semibold text-xs">Automated Status</TableHead>
                    <TableHead className="font-semibold text-xs">Autonomous Resolution Audit</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {filteredBookings.map((b) => (
                    <TableRow key={b.id} className="hover:bg-slate-50/50">
                      <TableCell className="font-mono text-xs font-bold text-slate-900">
                        {b.id}
                        <div className="text-[10px] text-slate-400 font-normal">{b.timestamp}</div>
                      </TableCell>
                      <TableCell>
                        <div className="font-semibold text-xs text-slate-800">{b.facultyName}</div>
                        <div className="text-[10px] font-mono text-blue-600">{b.facultyEmail}</div>
                      </TableCell>
                      <TableCell className="text-xs text-slate-700">
                        <div className="font-medium text-slate-900">{b.facility}</div>
                        <div className="text-slate-500 text-[11px]">{b.date} • {b.timeSlot}</div>
                      </TableCell>
                      <TableCell className="text-xs text-slate-600">
                        <div className="font-medium text-slate-900">{b.course}</div>
                        <div className="text-[11px] text-slate-500">Div {b.division} ({b.batch})</div>
                      </TableCell>
                      <TableCell>
                        <span className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[10px] font-bold ${
                          b.priority === "CRITICAL" ? "bg-red-100 text-red-800 border border-red-200" :
                          b.priority === "HIGH" ? "bg-blue-100 text-blue-800 border border-blue-200" :
                          b.priority === "MEDIUM" ? "bg-amber-100 text-amber-800 border border-amber-200" :
                          "bg-slate-100 text-slate-800 border border-slate-200"
                        }`}>
                          {b.priority} ({b.priorityScore})
                        </span>
                      </TableCell>
                      <TableCell>
                        <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-emerald-100 text-emerald-800 border border-emerald-200">
                          <CheckCircle2 className="h-3 w-3 text-emerald-600" />
                          {b.status}
                        </span>
                      </TableCell>
                      <TableCell className="text-xs text-slate-600 max-w-sm">
                        <p className="text-[11px] text-slate-700 font-mono leading-relaxed">
                          {b.systemResolution}
                        </p>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </CardContent>
          </Card>
        </div>
      )}

      {/* ================= Tab 3: Student Directory (All Years) ================= */}
      {activeTab === "students" && (
        <Card className="border shadow-sm bg-white">
          <CardHeader className="border-b pb-3 flex flex-col md:flex-row md:items-center justify-between gap-4">
            <div>
              <CardTitle className="text-base font-bold text-slate-900 flex items-center gap-2">
                <GraduationCap className="h-5 w-5 text-red-700" />
                Department Student Directory — {deptCode} ({filteredStudents.length} Students)
              </CardTitle>
              <p className="text-xs text-slate-500 mt-0.5">
                Complete student records across Years 1 to 4 with strictly 4 Divisions (A, B, C, D) and assigned lab batches.
              </p>
            </div>

            <div className="flex flex-wrap items-center gap-3">
              {/* Year Filter */}
              <div className="flex items-center gap-1.5 text-xs">
                <span className="text-slate-500 font-medium">Year:</span>
                <select
                  value={studentYearFilter}
                  onChange={(e) => {
                    setStudentYearFilter(e.target.value === "ALL" ? "ALL" : Number(e.target.value));
                    setStudentPage(1);
                  }}
                  className="border rounded-lg px-2.5 py-1.5 bg-slate-50 text-slate-800 text-xs font-medium"
                >
                  <option value="ALL">All Years (1-4)</option>
                  <option value="1">1st Year (Sem 1)</option>
                  <option value="2">2nd Year (Sem 3)</option>
                  <option value="3">3rd Year (Sem 5)</option>
                  <option value="4">4th Year (Sem 7)</option>
                </select>
              </div>

              {/* Division Filter */}
              <div className="flex items-center gap-1.5 text-xs">
                <span className="text-slate-500 font-medium">Division:</span>
                <select
                  value={studentDivFilter}
                  onChange={(e) => {
                    setStudentDivFilter(e.target.value);
                    setStudentPage(1);
                  }}
                  className="border rounded-lg px-2.5 py-1.5 bg-slate-50 text-slate-800 text-xs font-medium"
                >
                  <option value="ALL">All Divisions (A-D)</option>
                  <option value="A">Division A</option>
                  <option value="B">Division B</option>
                  <option value="C">Division C</option>
                  <option value="D">Division D</option>
                </select>
              </div>

              {/* Search Bar */}
              <div className="relative">
                <Search className="h-3.5 w-3.5 text-slate-400 absolute left-2.5 top-2.5" />
                <input
                  type="text"
                  placeholder="Search Name, USN, Roll..."
                  value={studentSearch}
                  onChange={(e) => {
                    setStudentSearch(e.target.value);
                    setStudentPage(1);
                  }}
                  className="pl-8 pr-3 py-1.5 border rounded-lg text-xs bg-slate-50 focus:bg-white w-48 focus:w-60 transition"
                />
              </div>
            </div>
          </CardHeader>

          <CardContent className="p-0">
            <Table>
              <TableHeader>
                <TableRow className="bg-slate-50">
                  <TableHead className="font-semibold text-xs">Roll No</TableHead>
                  <TableHead className="font-semibold text-xs">USN</TableHead>
                  <TableHead className="font-semibold text-xs">Student Full Name</TableHead>
                  <TableHead className="font-semibold text-xs">Institutional Email</TableHead>
                  <TableHead className="font-semibold text-xs">Year & Semester</TableHead>
                  <TableHead className="font-semibold text-xs">Division</TableHead>
                  <TableHead className="font-semibold text-xs">Lab Batch</TableHead>
                  <TableHead className="font-semibold text-xs text-right">Status</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {paginatedStudents.length === 0 ? (
                  <TableRow>
                    <TableCell colSpan={8} className="text-center py-8 text-slate-400 text-sm">
                      No student records found matching the filters.
                    </TableCell>
                  </TableRow>
                ) : (
                  paginatedStudents.map((s) => (
                    <TableRow key={s.usn} className="hover:bg-slate-50/50">
                      <TableCell className="font-mono text-xs font-bold text-slate-700">{s.rollNo}</TableCell>
                      <TableCell className="font-mono text-xs font-semibold text-blue-700">{s.usn}</TableCell>
                      <TableCell className="font-semibold text-xs text-slate-900">{s.name}</TableCell>
                      <TableCell className="text-xs text-slate-500 font-mono">{s.email}</TableCell>
                      <TableCell className="text-xs text-slate-700">Year {s.year} • {s.semester}</TableCell>
                      <TableCell>
                        <span className="px-2 py-0.5 rounded text-[11px] font-bold font-mono bg-slate-100 text-slate-800 border">
                          Div {s.division}
                        </span>
                      </TableCell>
                      <TableCell className="text-xs text-slate-600 font-medium">{s.labBatch}</TableCell>
                      <TableCell className="text-right">
                        <span className="px-2 py-0.5 rounded-full text-[10px] font-semibold bg-emerald-100 text-emerald-800">
                          Active
                        </span>
                      </TableCell>
                    </TableRow>
                  ))
                )}
              </TableBody>
            </Table>

            {/* Pagination Controls */}
            <div className="flex items-center justify-between p-4 border-t text-xs text-slate-600">
              <div>
                Showing <span className="font-bold text-slate-900">{(studentPage - 1) * studentsPerPage + 1}</span> to{" "}
                <span className="font-bold text-slate-900">
                  {Math.min(studentPage * studentsPerPage, filteredStudents.length)}
                </span>{" "}
                of <span className="font-bold text-slate-900">{filteredStudents.length}</span> students
              </div>

              <div className="flex items-center gap-2">
                <button
                  disabled={studentPage <= 1}
                  onClick={() => setStudentPage(p => Math.max(1, p - 1))}
                  className="px-2.5 py-1.5 border rounded-lg bg-white hover:bg-slate-50 disabled:opacity-40 disabled:cursor-not-allowed flex items-center gap-1"
                >
                  <ChevronLeft className="h-3.5 w-3.5" /> Previous
                </button>
                <span className="font-medium text-slate-700">
                  Page {studentPage} of {totalPages}
                </span>
                <button
                  disabled={studentPage >= totalPages}
                  onClick={() => setStudentPage(p => Math.min(totalPages, p + 1))}
                  className="px-2.5 py-1.5 border rounded-lg bg-white hover:bg-slate-50 disabled:opacity-40 disabled:cursor-not-allowed flex items-center gap-1"
                >
                  Next <ChevronRight className="h-3.5 w-3.5" />
                </button>
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {/* ================= Tab 4: Faculty Roster ================= */}
      {activeTab === "faculty" && (
        <Card className="border shadow-sm bg-white">
          <CardHeader className="border-b pb-3">
            <CardTitle className="text-base font-bold text-slate-900">
              Department Faculty Directory — {deptCode} ({dept?.faculty?.length || 0} Members)
            </CardTitle>
          </CardHeader>
          <CardContent className="p-0">
            <Table>
              <TableHeader>
                <TableRow className="bg-slate-50">
                  <TableHead className="font-semibold text-xs">Faculty Name</TableHead>
                  <TableHead className="font-semibold text-xs">Designation</TableHead>
                  <TableHead className="font-semibold text-xs">Cabin / Office</TableHead>
                  <TableHead className="font-semibold text-xs">Email</TableHead>
                  <TableHead className="font-semibold text-xs">Specialization</TableHead>
                  <TableHead className="font-semibold text-xs">Weekly Cap</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {(dept?.faculty || []).map((f: any, idx: number) => (
                  <TableRow key={idx} className="hover:bg-slate-50/50">
                    <TableCell className="font-semibold text-xs text-slate-900">{f.name}</TableCell>
                    <TableCell className="text-xs text-slate-700">{f.designation}</TableCell>
                    <TableCell className="font-mono text-xs text-slate-500">{f.office || "Faculty Cabin"}</TableCell>
                    <TableCell className="text-xs text-blue-600 font-mono">{f.email}</TableCell>
                    <TableCell className="text-xs text-slate-600 max-w-xs truncate">{f.specialization}</TableCell>
                    <TableCell className="text-xs font-bold text-slate-800">{f.loadCap || 16} hrs/wk</TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </CardContent>
        </Card>
      )}

      {/* ================= Tab 5: Timetables ================= */}
      {activeTab === "timetables" && (
        <div className="space-y-4">
          <div className="bg-white p-4 rounded-xl border flex flex-wrap items-center justify-between gap-4">
            <div className="flex flex-wrap items-center gap-3">
              <div className="flex items-center gap-1.5 text-xs font-semibold text-slate-700">
                <span>Select Cohort Year:</span>
                <div className="flex border rounded-lg overflow-hidden">
                  {(["Y1", "Y2", "Y3", "Y4"] as const).map(y => (
                    <button
                      key={y}
                      onClick={() => setSelectedYear(y)}
                      className={`px-3 py-1.5 text-xs font-semibold transition ${
                        selectedYear === y ? "bg-red-700 text-white" : "bg-slate-50 text-slate-600 hover:bg-slate-100"
                      }`}
                    >
                      {y} ({yearSemLabels[y]?.sem})
                    </button>
                  ))}
                </div>
              </div>

              <div className="flex items-center gap-1.5 text-xs font-semibold text-slate-700">
                <span>Division:</span>
                <div className="flex border rounded-lg overflow-hidden">
                  {(["A", "B", "C", "D"] as const).map(d => (
                    <button
                      key={d}
                      onClick={() => setSelectedDiv(d)}
                      className={`px-3 py-1.5 text-xs font-semibold transition ${
                        selectedDiv === d ? "bg-slate-900 text-white" : "bg-slate-50 text-slate-600 hover:bg-slate-100"
                      }`}
                    >
                      Div {d}
                    </button>
                  ))}
                </div>
              </div>
            </div>

            <div className="text-xs text-slate-500">
              Showing official schedule for <span className="font-bold text-slate-900">{deptCode} • {yearSemLabels[selectedYear]?.label} • Division {selectedDiv}</span>
            </div>
          </div>

          <Card className="border shadow-sm bg-white overflow-hidden">
            <CardHeader className="border-b pb-3">
              <CardTitle className="text-base font-bold text-slate-900 flex items-center justify-between">
                <span>Weekly Timetable Matrix — {yearSemLabels[selectedYear]?.label} (Div {selectedDiv})</span>
                <span className="text-xs font-normal text-slate-500">
                  {timetableEntries.length} Sessions Scheduled
                </span>
              </CardTitle>
            </CardHeader>
            <CardContent className="p-0 overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="bg-slate-50 border-b">
                    <th className="p-3 font-semibold text-slate-700 w-24">Day</th>
                    <th className="p-3 font-semibold text-slate-700">08:00 - 09:00</th>
                    <th className="p-3 font-semibold text-slate-700">09:00 - 10:00</th>
                    <th className="p-3 font-semibold text-slate-700">10:30 - 11:30</th>
                    <th className="p-3 font-semibold text-slate-700">11:30 - 12:30</th>
                    <th className="p-3 font-semibold text-slate-700">01:30 - 03:30 (Lab/Lec)</th>
                    <th className="p-3 font-semibold text-slate-700">03:30 - 05:30</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {days.map((day) => {
                    const dayEntries = timetableEntries.filter((e) => e.day === day);
                    return (
                      <tr key={day} className="hover:bg-slate-50/50">
                        <td className="p-3 font-bold text-slate-900 bg-slate-50/80">{day}</td>
                        {["08:00 - 09:00", "09:00 - 10:00", "10:30 - 11:30", "11:30 - 12:30", "01:30 - 03:30", "03:30 - 05:30"].map((slot, sIdx) => {
                          const slotEntry = dayEntries.find((e) => {
                            if (slot === "01:30 - 03:30") {
                              return e.time.includes("01:30") || e.time.includes("02:30");
                            }
                            if (slot === "03:30 - 05:30") {
                              return e.time.includes("03:30") || e.time.includes("04:30");
                            }
                            return e.time.includes(slot.slice(0, 5));
                          });

                          return (
                            <td key={sIdx} className="p-2 border-r last:border-0 align-top min-w-[130px]">
                              {slotEntry ? (
                                <div className={`p-2 rounded border text-[11px] ${
                                  slotEntry.type?.toLowerCase().includes("lab")
                                    ? "bg-amber-50 border-amber-200 text-amber-900"
                                    : "bg-blue-50 border-blue-200 text-blue-900"
                                }`}>
                                  <div className="font-bold leading-tight">{slotEntry.code}</div>
                                  <div className="text-[10px] truncate mt-0.5">{slotEntry.subject}</div>
                                  <div className="text-[10px] font-mono mt-1 text-slate-600 flex items-center justify-between">
                                    <span>{slotEntry.room}</span>
                                    {slotEntry.batch && <span>({slotEntry.batch})</span>}
                                  </div>
                                  <div className="text-[9px] text-slate-500 mt-0.5 truncate">{slotEntry.faculty}</div>
                                </div>
                              ) : (
                                <div className="h-14 flex items-center justify-center text-slate-300 text-[10px]">
                                  —
                                </div>
                              )}
                            </td>
                          );
                        })}
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </CardContent>
          </Card>
        </div>
      )}

      {/* ================= Tab 6: Courses ================= */}
      {activeTab === "courses" && (
        <Card className="border shadow-sm bg-white">
          <CardHeader className="border-b pb-3">
            <CardTitle className="text-base font-bold text-slate-900">
              Department Curriculum Courses — {deptCode}
            </CardTitle>
          </CardHeader>
          <CardContent className="p-0">
            <Table>
              <TableHeader>
                <TableRow className="bg-slate-50">
                  <TableHead className="font-semibold text-xs">Course Code</TableHead>
                  <TableHead className="font-semibold text-xs">Course Title</TableHead>
                  <TableHead className="font-semibold text-xs">Credits</TableHead>
                  <TableHead className="font-semibold text-xs">Type</TableHead>
                  <TableHead className="font-semibold text-xs">Semester</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {(dept?.courses || []).map((c: any, idx: number) => (
                  <TableRow key={idx} className="hover:bg-slate-50/50">
                    <TableCell className="font-mono text-xs font-bold text-slate-900">{c.code}</TableCell>
                    <TableCell className="font-semibold text-xs text-slate-800">{c.title}</TableCell>
                    <TableCell className="text-xs text-slate-600">{c.credits}</TableCell>
                    <TableCell>
                      <span className={`px-2 py-0.5 rounded text-[10px] font-semibold ${
                        c.type?.toLowerCase().includes("lab") 
                          ? "bg-amber-100 text-amber-800" 
                          : "bg-blue-100 text-blue-800"
                      }`}>
                        {c.type}
                      </span>
                    </TableCell>
                    <TableCell className="text-xs text-slate-500">{c.semester || "Odd Semester"}</TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
