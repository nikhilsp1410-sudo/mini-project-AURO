import React, { useState, useMemo, useEffect } from "react";
import { useAuth } from "@/context/AuthContext";
import { api } from "@/services/api";
import HODDashboardPage from "./HODDashboardPage";
import StudentDashboardPage from "./StudentDashboardPage";
import FacultyDashboardPage from "./FacultyDashboardPage";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { 
  Building, Users, Layers, ShieldAlert, Activity, 
  Clock, Calendar, CheckSquare, Sparkles, AlertTriangle,
  GraduationCap, Search, Download, ChevronLeft, ChevronRight,
  Filter, FlaskConical, BookOpen, ShieldCheck
} from "lucide-react";
import { Link } from "react-router-dom";
import { CAMPUS_DATA } from "@/data/campusData";
import { ALL_STUDENTS, StudentRecord } from "@/data/studentsData";

export default function DashboardPage() {
  const { user } = useAuth();
  const role = user?.role || "admin";

  // Dispatch to role-tailored dashboards
  if (role === "coordinator") {
    // Head of Department: strictly locked to user.department
    return <HODDashboardPage />;
  }

  if (role === "student") {
    return <StudentDashboardPage />;
  }

  if (role === "faculty") {
    return <FacultyDashboardPage />;
  }

  // ================= ADMIN (DEAN OF ACADEMICS) CAMPUS-WIDE DASHBOARD =================
  const depts: Record<string, any> = CAMPUS_DATA.departments || {};
  const deptKeys = Object.keys(depts);

  const [adminTab, setAdminTab] = useState<"overview" | "students" | "faculty" | "labs">("overview");
  const [mongoAllStudents, setMongoAllStudents] = useState<StudentRecord[]>(ALL_STUDENTS);
  const [mongoDepts, setMongoDepts] = useState<Record<string, any>>(depts);

  useEffect(() => {
    if (role !== "admin") return;
    api.getCampusOverview()
      .then((res) => {
        if (res?.departments && Object.keys(res.departments).length > 0) {
          setMongoDepts(res.departments);
        }
      })
      .catch(() => {});

    // Fetch all students across 4 departments from MongoDB
    Promise.all([
      api.getStudents({ department: "CSE", limit: 1000 }),
      api.getStudents({ department: "ECE", limit: 1000 }),
      api.getStudents({ department: "MECH", limit: 1000 }),
      api.getStudents({ department: "CIVIL", limit: 1000 }),
    ])
      .then((results) => {
        const combined: StudentRecord[] = [];
        results.forEach((r) => {
          (r?.students || []).forEach((s: any) => {
            combined.push({
              usn: s.usn,
              rollNo: s.roll_no,
              name: s.name,
              email: s.email,
              labBatch: s.lab_batch,
              division: s.division,
              year: s.year,
              department: s.department,
              semester: `Sem ${s.year * 2 - 1}`,
            });
          });
        });
        if (combined.length > 0) {
          setMongoAllStudents(combined);
        }
      })
      .catch(() => {});
  }, [role]);

  // Admin Student Directory State
  const [deptFilter, setDeptFilter] = useState<string>("ALL");
  const [yearFilter, setYearFilter] = useState<number | "ALL">("ALL");
  const [divFilter, setDivFilter] = useState<string | "ALL">("ALL");
  const [searchQuery, setSearchQuery] = useState<string>("");
  const [studentPage, setStudentPage] = useState<number>(1);
  const studentsPerPage = 25;

  // Admin Faculty Directory State
  const [facultyDeptFilter, setFacultyDeptFilter] = useState<string>("ALL");
  const [facultySearch, setFacultySearch] = useState<string>("");

  // Aggregate all faculty across all 4 departments for Admin view
  const allFaculty = useMemo(() => {
    const list: any[] = [];
    Object.entries(mongoDepts).forEach(([code, deptObj]: [string, any]) => {
      (deptObj.faculty || []).forEach((f: any) => {
        list.push({ ...f, department: code });
      });
    });
    return list;
  }, [mongoDepts]);

  // Filtered Students for Admin (Full Campus Access from MongoDB)
  const filteredStudents = useMemo(() => {
    return mongoAllStudents.filter((s) => {
      if (deptFilter !== "ALL" && s.department !== deptFilter) return false;
      if (yearFilter !== "ALL" && s.year !== yearFilter) return false;
      if (divFilter !== "ALL" && s.division !== divFilter) return false;
      if (searchQuery.trim()) {
        const q = searchQuery.toLowerCase();
        const match =
          s.name.toLowerCase().includes(q) ||
          s.usn.toLowerCase().includes(q) ||
          String(s.rollNo).includes(q) ||
          s.email.toLowerCase().includes(q) ||
          s.department.toLowerCase().includes(q);
        if (!match) return false;
      }
      return true;
    });
  }, [deptFilter, yearFilter, divFilter, searchQuery]);

  const totalStudentPages = Math.ceil(filteredStudents.length / studentsPerPage) || 1;
  const paginatedStudents = useMemo(() => {
    const start = (studentPage - 1) * studentsPerPage;
    return filteredStudents.slice(start, start + studentsPerPage);
  }, [filteredStudents, studentPage]);

  // Filtered Faculty for Admin
  const filteredFaculty = useMemo(() => {
    return allFaculty.filter((f) => {
      if (facultyDeptFilter !== "ALL" && f.department !== facultyDeptFilter) return false;
      if (facultySearch.trim()) {
        const q = facultySearch.toLowerCase();
        const match =
          f.name.toLowerCase().includes(q) ||
          f.department.toLowerCase().includes(q) ||
          f.designation.toLowerCase().includes(q) ||
          f.specialization.toLowerCase().includes(q) ||
          (f.office && f.office.toLowerCase().includes(q));
        if (!match) return false;
      }
      return true;
    });
  }, [allFaculty, facultyDeptFilter, facultySearch]);

  const handleExportStudentsCSV = () => {
    const headers = ["Roll No", "USN", "Name", "Email", "Department", "Year", "Semester", "Division", "Lab Batch"];
    const rows = filteredStudents.map((s) => [
      s.rollNo,
      s.usn,
      `"${s.name}"`,
      s.email,
      s.department,
      s.year,
      `"${s.semester}"`,
      s.division,
      `"${s.labBatch}"`,
    ]);
    const csvContent = "data:text/csv;charset=utf-8," + [headers.join(","), ...rows.map((e) => e.join(","))].join("\n");
    const encodedUri = encodeURI(csvContent);
    const link = document.createElement("a");
    link.setAttribute("href", encodedUri);
    link.setAttribute("download", `AURO_Campus_Student_Master_Directory_${deptFilter}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  return (
    <div className="space-y-6">
      {/* Admin Executive Header */}
      <div className="bg-white p-6 rounded-xl border shadow-sm flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <span className="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-red-100 text-red-800">
              Campus Executive Authority
            </span>
            <span className="text-xs text-slate-500">• Dr. Praveen A. Ghorpade (Dean of Academics)</span>
          </div>
          <h1 className="text-2xl font-bold text-slate-900 mt-1">AURO Campus Resource Orchestration</h1>
          <p className="text-slate-600 text-sm">
            Complete institutional oversight across all 4 engineering departments, all 3,680 students, 128 faculty, and 24 laboratories.
          </p>
        </div>

        <div className="flex items-center gap-3">
          <span className="text-xs bg-emerald-100 text-emerald-800 px-3 py-1.5 rounded-lg font-bold flex items-center gap-1.5">
            <ShieldCheck className="h-4 w-4 text-emerald-700" /> Complete Campus Authority
          </span>
        </div>
      </div>

      {/* Campus Summary KPI Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card className="p-4 border bg-white">
          <div className="flex items-center justify-between">
            <div>
              <span className="text-xs font-medium text-slate-500 uppercase">Enrolled Students</span>
              <div className="text-2xl font-bold text-slate-900 mt-1">{ALL_STUDENTS.length}</div>
              <span className="text-xs text-slate-500 mt-1">4 Depts • 16 Divisions (A-D)</span>
            </div>
            <div className="w-10 h-10 rounded-lg bg-indigo-50 text-indigo-600 flex items-center justify-center">
              <GraduationCap className="h-5 w-5" />
            </div>
          </div>
        </Card>

        <Card className="p-4 border bg-white">
          <div className="flex items-center justify-between">
            <div>
              <span className="text-xs font-medium text-slate-500 uppercase">Teaching Faculty</span>
              <div className="text-2xl font-bold text-slate-900 mt-1">{allFaculty.length}</div>
              <span className="text-xs text-slate-500 mt-1">32 Faculty per Department</span>
            </div>
            <div className="w-10 h-10 rounded-lg bg-blue-50 text-blue-600 flex items-center justify-center">
              <Users className="h-5 w-5" />
            </div>
          </div>
        </Card>

        <Card className="p-4 border bg-white">
          <div className="flex items-center justify-between">
            <div>
              <span className="text-xs font-medium text-slate-500 uppercase">Active Departments</span>
              <div className="text-2xl font-bold text-slate-900 mt-1">4 Depts</div>
              <span className="text-xs text-slate-500 mt-1">CSE, ECE, MECH, CIVIL</span>
            </div>
            <div className="w-10 h-10 rounded-lg bg-red-50 text-red-600 flex items-center justify-center">
              <Building className="h-5 w-5" />
            </div>
          </div>
        </Card>

        <Card className="p-4 border bg-white">
          <div className="flex items-center justify-between">
            <div>
              <span className="text-xs font-medium text-slate-500 uppercase">Specialized Labs</span>
              <div className="text-2xl font-bold text-slate-900 mt-1">24 Labs</div>
              <span className="text-xs text-emerald-600 font-semibold mt-1">100% Operational Status</span>
            </div>
            <div className="w-10 h-10 rounded-lg bg-emerald-50 text-emerald-600 flex items-center justify-center">
              <FlaskConical className="h-5 w-5" />
            </div>
          </div>
        </Card>
      </div>

      {/* Navigation Tabs for Admin */}
      <div className="flex flex-wrap border-b gap-2 text-sm">
        <button
          onClick={() => setAdminTab("overview")}
          className={`pb-2.5 px-4 font-semibold border-b-2 transition cursor-pointer ${
            adminTab === "overview"
              ? "border-red-700 text-red-700"
              : "border-transparent text-slate-500 hover:text-slate-800"
          }`}
        >
          Campus Overview
        </button>

        <button
          onClick={() => setAdminTab("students")}
          className={`pb-2.5 px-4 font-semibold border-b-2 transition cursor-pointer flex items-center gap-1.5 ${
            adminTab === "students"
              ? "border-red-700 text-red-700"
              : "border-transparent text-slate-500 hover:text-slate-800"
          }`}
        >
          <GraduationCap className="h-4 w-4" />
          University Student Master Directory ({ALL_STUDENTS.length})
        </button>

        <button
          onClick={() => setAdminTab("faculty")}
          className={`pb-2.5 px-4 font-semibold border-b-2 transition cursor-pointer flex items-center gap-1.5 ${
            adminTab === "faculty"
              ? "border-red-700 text-red-700"
              : "border-transparent text-slate-500 hover:text-slate-800"
          }`}
        >
          <Users className="h-4 w-4" />
          University Faculty Master Directory ({allFaculty.length})
        </button>

        <button
          onClick={() => setAdminTab("labs")}
          className={`pb-2.5 px-4 font-semibold border-b-2 transition cursor-pointer flex items-center gap-1.5 ${
            adminTab === "labs"
              ? "border-red-700 text-red-700"
              : "border-transparent text-slate-500 hover:text-slate-800"
          }`}
        >
          <FlaskConical className="h-4 w-4" />
          Campus Specialized Laboratories (24)
        </button>
      </div>

      {/* ================= Tab 1: Overview ================= */}
      {adminTab === "overview" && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {deptKeys.map((code) => {
              const d = depts[code];
              const snap = d.overview?.snapshot || {};
              const deptStudentCount = ALL_STUDENTS.filter((s) => s.department === code).length;
              return (
                <Card key={code} className="border shadow-sm bg-white overflow-hidden">
                  <div className="bg-slate-900 p-4 text-white flex items-center justify-between">
                    <div>
                      <span className="text-[10px] font-bold uppercase tracking-wider text-red-400">Department</span>
                      <h3 className="text-lg font-bold">{d.name} ({code})</h3>
                    </div>
                    <span className="text-xs bg-slate-800 text-slate-300 px-2.5 py-1 rounded border border-slate-700">
                      {snap["Building"] || "Block A"}
                    </span>
                  </div>

                  <CardContent className="p-5 space-y-3 text-sm">
                    <div className="flex justify-between py-1.5 border-b text-xs">
                      <span className="text-slate-500">Enrolled Students:</span>
                      <span className="font-bold text-slate-900">{deptStudentCount} Students (4 Divisions A-D)</span>
                    </div>
                    <div className="flex justify-between py-1.5 border-b text-xs">
                      <span className="text-slate-500">Faculty Strength:</span>
                      <span className="font-semibold text-slate-800">{d.faculty?.length || 32} Members</span>
                    </div>
                    <div className="flex justify-between py-1.5 border-b text-xs">
                      <span className="text-slate-500">Classrooms & Labs:</span>
                      <span className="font-semibold text-slate-800">{snap["Classrooms"] || "12 Classes"} • 6 Labs</span>
                    </div>
                    <div className="flex justify-between py-1.5 border-b text-xs">
                      <span className="text-slate-500">Weekly Scheduled Sessions:</span>
                      <span className="font-semibold text-slate-800">1072 Sessions across 16 Divisions</span>
                    </div>
                    <div className="pt-2 text-xs">
                      <span className="text-slate-500 block mb-1">Key Specialized Labs:</span>
                      <p className="text-[11px] text-slate-600 bg-slate-50 p-2 rounded border truncate">
                        {snap["Specialized Labs"] || "Specialized computing, testing & research laboratories"}
                      </p>
                    </div>
                  </CardContent>
                </Card>
              );
            })}
          </div>

          {/* Quick Tools */}
          <Card className="border bg-white p-5">
            <CardTitle className="text-base font-bold text-slate-900 mb-3">Admin Executive Actions</CardTitle>
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-sm">
              <Link
                to="/timetable"
                className="p-3.5 rounded-lg border bg-slate-50 hover:bg-slate-100 transition flex items-center gap-3 font-semibold text-slate-800"
              >
                <Calendar className="h-5 w-5 text-red-700" />
                <span>Multi-Year Master Timetables</span>
              </Link>
              <Link
                to="/resources"
                className="p-3.5 rounded-lg border bg-slate-50 hover:bg-slate-100 transition flex items-center gap-3 font-semibold text-slate-800"
              >
                <Layers className="h-5 w-5 text-blue-600" />
                <span>Facility & Room Management</span>
              </Link>
              <Link
                to="/audit"
                className="p-3.5 rounded-lg border bg-slate-50 hover:bg-slate-100 transition flex items-center gap-3 font-semibold text-slate-800"
              >
                <ShieldAlert className="h-5 w-5 text-amber-600" />
                <span>University Security & Audit Logs</span>
              </Link>
            </div>
          </Card>
        </div>
      )}

      {/* ================= Tab 2: Campus Student Master Directory ================= */}
      {adminTab === "students" && (
        <Card className="border shadow-sm bg-white">
          <CardHeader className="border-b pb-3 flex flex-col md:flex-row md:items-center justify-between gap-4">
            <div>
              <CardTitle className="text-base font-bold text-slate-900 flex items-center gap-2">
                <GraduationCap className="h-5 w-5 text-red-700" />
                University Student Master Directory — All Departments ({filteredStudents.length} Students)
              </CardTitle>
              <p className="text-xs text-slate-500 mt-0.5">
                Centralized student records across CSE, ECE, MECH, and CIVIL (Years 1 to 4, strictly 4 Divisions A-D).
              </p>
            </div>

            <div className="flex flex-wrap items-center gap-3">
              <button
                onClick={handleExportStudentsCSV}
                className="flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium border rounded-lg bg-white hover:bg-slate-50 text-slate-700 shadow-sm transition"
              >
                <Download className="h-3.5 w-3.5" /> Export Directory (.CSV)
              </button>
            </div>
          </CardHeader>

          {/* Filters Bar */}
          <div className="p-4 border-b bg-slate-50/50 flex flex-wrap items-center justify-between gap-4 text-xs">
            <div className="flex flex-wrap items-center gap-3">
              {/* Department Filter */}
              <div className="flex items-center gap-1.5">
                <span className="font-semibold text-slate-700">Department:</span>
                <select
                  value={deptFilter}
                  onChange={(e) => {
                    setDeptFilter(e.target.value);
                    setStudentPage(1);
                  }}
                  className="border rounded-lg px-2.5 py-1.5 bg-white text-slate-800 font-medium"
                >
                  <option value="ALL">All Departments ({ALL_STUDENTS.length})</option>
                  <option value="CSE">CSE (920 Students)</option>
                  <option value="ECE">ECE (920 Students)</option>
                  <option value="MECH">MECH (920 Students)</option>
                  <option value="CIVIL">CIVIL (920 Students)</option>
                </select>
              </div>

              {/* Year Filter */}
              <div className="flex items-center gap-1.5">
                <span className="font-semibold text-slate-700">Year:</span>
                <select
                  value={yearFilter}
                  onChange={(e) => {
                    setYearFilter(e.target.value === "ALL" ? "ALL" : Number(e.target.value));
                    setStudentPage(1);
                  }}
                  className="border rounded-lg px-2.5 py-1.5 bg-white text-slate-800 font-medium"
                >
                  <option value="ALL">All Years (1-4)</option>
                  <option value="1">1st Year (Sem 1)</option>
                  <option value="2">2nd Year (Sem 3)</option>
                  <option value="3">3rd Year (Sem 5)</option>
                  <option value="4">4th Year (Sem 7)</option>
                </select>
              </div>

              {/* Division Filter */}
              <div className="flex items-center gap-1.5">
                <span className="font-semibold text-slate-700">Division:</span>
                <select
                  value={divFilter}
                  onChange={(e) => {
                    setDivFilter(e.target.value);
                    setStudentPage(1);
                  }}
                  className="border rounded-lg px-2.5 py-1.5 bg-white text-slate-800 font-medium"
                >
                  <option value="ALL">All Divisions (A-D)</option>
                  <option value="A">Division A</option>
                  <option value="B">Division B</option>
                  <option value="C">Division C</option>
                  <option value="D">Division D</option>
                </select>
              </div>
            </div>

            {/* Search Input */}
            <div className="relative">
              <Search className="h-3.5 w-3.5 text-slate-400 absolute left-2.5 top-2.5" />
              <input
                type="text"
                placeholder="Search Name, USN, Dept..."
                value={searchQuery}
                onChange={(e) => {
                  setSearchQuery(e.target.value);
                  setStudentPage(1);
                }}
                className="pl-8 pr-3 py-1.5 border rounded-lg bg-white w-52 focus:w-64 transition"
              />
            </div>
          </div>

          <CardContent className="p-0">
            <Table>
              <TableHeader>
                <TableRow className="bg-slate-50">
                  <TableHead className="font-semibold text-xs">Roll No</TableHead>
                  <TableHead className="font-semibold text-xs">USN</TableHead>
                  <TableHead className="font-semibold text-xs">Student Full Name</TableHead>
                  <TableHead className="font-semibold text-xs">Department</TableHead>
                  <TableHead className="font-semibold text-xs">Email</TableHead>
                  <TableHead className="font-semibold text-xs">Year & Sem</TableHead>
                  <TableHead className="font-semibold text-xs">Division</TableHead>
                  <TableHead className="font-semibold text-xs">Lab Batch</TableHead>
                  <TableHead className="font-semibold text-xs text-right">Status</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {paginatedStudents.length === 0 ? (
                  <TableRow>
                    <TableCell colSpan={9} className="text-center py-8 text-slate-400 text-sm">
                      No student records found matching the filters.
                    </TableCell>
                  </TableRow>
                ) : (
                  paginatedStudents.map((s) => (
                    <TableRow key={s.usn} className="hover:bg-slate-50/50">
                      <TableCell className="font-mono text-xs font-bold text-slate-700">{s.rollNo}</TableCell>
                      <TableCell className="font-mono text-xs font-semibold text-blue-700">{s.usn}</TableCell>
                      <TableCell className="font-semibold text-xs text-slate-900">{s.name}</TableCell>
                      <TableCell>
                        <span className="px-2 py-0.5 rounded text-[10px] font-bold font-mono bg-red-100 text-red-800 border border-red-200">
                          {s.department}
                        </span>
                      </TableCell>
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
                  onClick={() => setStudentPage((p) => Math.max(1, p - 1))}
                  className="px-2.5 py-1.5 border rounded-lg bg-white hover:bg-slate-50 disabled:opacity-40 disabled:cursor-not-allowed flex items-center gap-1"
                >
                  <ChevronLeft className="h-3.5 w-3.5" /> Previous
                </button>
                <span className="font-medium text-slate-700">
                  Page {studentPage} of {totalStudentPages}
                </span>
                <button
                  disabled={studentPage >= totalStudentPages}
                  onClick={() => setStudentPage((p) => Math.min(totalStudentPages, p + 1))}
                  className="px-2.5 py-1.5 border rounded-lg bg-white hover:bg-slate-50 disabled:opacity-40 disabled:cursor-not-allowed flex items-center gap-1"
                >
                  Next <ChevronRight className="h-3.5 w-3.5" />
                </button>
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {/* ================= Tab 3: Campus Faculty Master Directory ================= */}
      {adminTab === "faculty" && (
        <Card className="border shadow-sm bg-white">
          <CardHeader className="border-b pb-3 flex flex-col md:flex-row md:items-center justify-between gap-4">
            <div>
              <CardTitle className="text-base font-bold text-slate-900 flex items-center gap-2">
                <Users className="h-5 w-5 text-red-700" />
                University Faculty Master Directory — All Departments ({filteredFaculty.length} Members)
              </CardTitle>
              <p className="text-xs text-slate-500 mt-0.5">
                Centralized faculty records across CSE, ECE, MECH, and CIVIL with cabin locations and load caps.
              </p>
            </div>

            <div className="flex flex-wrap items-center gap-3 text-xs">
              <div className="flex items-center gap-1.5">
                <span className="font-semibold text-slate-700">Department:</span>
                <select
                  value={facultyDeptFilter}
                  onChange={(e) => setFacultyDeptFilter(e.target.value)}
                  className="border rounded-lg px-2.5 py-1.5 bg-slate-50 text-slate-800 font-medium"
                >
                  <option value="ALL">All Departments (128)</option>
                  <option value="CSE">CSE (32 Faculty)</option>
                  <option value="ECE">ECE (32 Faculty)</option>
                  <option value="MECH">MECH (32 Faculty)</option>
                  <option value="CIVIL">CIVIL (32 Faculty)</option>
                </select>
              </div>

              <div className="relative">
                <Search className="h-3.5 w-3.5 text-slate-400 absolute left-2.5 top-2.5" />
                <input
                  type="text"
                  placeholder="Search Faculty, Cabin..."
                  value={facultySearch}
                  onChange={(e) => setFacultySearch(e.target.value)}
                  className="pl-8 pr-3 py-1.5 border rounded-lg bg-slate-50 focus:bg-white w-48 focus:w-60 transition"
                />
              </div>
            </div>
          </CardHeader>

          <CardContent className="p-0">
            <Table>
              <TableHeader>
                <TableRow className="bg-slate-50">
                  <TableHead className="font-semibold text-xs">Faculty Name</TableHead>
                  <TableHead className="font-semibold text-xs">Department</TableHead>
                  <TableHead className="font-semibold text-xs">Designation</TableHead>
                  <TableHead className="font-semibold text-xs">Cabin / Office</TableHead>
                  <TableHead className="font-semibold text-xs">Institutional Email</TableHead>
                  <TableHead className="font-semibold text-xs">Specialization</TableHead>
                  <TableHead className="font-semibold text-xs text-right">Weekly Cap</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {filteredFaculty.map((f: any, idx: number) => (
                  <TableRow key={idx} className="hover:bg-slate-50/50">
                    <TableCell className="font-semibold text-xs text-slate-900">{f.name}</TableCell>
                    <TableCell>
                      <span className="px-2 py-0.5 rounded text-[10px] font-bold font-mono bg-blue-100 text-blue-800 border border-blue-200">
                        {f.department}
                      </span>
                    </TableCell>
                    <TableCell className="text-xs text-slate-700">{f.designation}</TableCell>
                    <TableCell className="font-mono text-xs text-slate-600">{f.office || "Faculty Cabin"}</TableCell>
                    <TableCell className="text-xs text-blue-600 font-mono">{f.email}</TableCell>
                    <TableCell className="text-xs text-slate-600 max-w-xs truncate">{f.specialization}</TableCell>
                    <TableCell className="text-xs font-bold text-slate-800 text-right">{f.loadCap || 16} hrs/wk</TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </CardContent>
        </Card>
      )}

      {/* ================= Tab 4: Campus Specialized Laboratories ================= */}
      {adminTab === "labs" && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {deptKeys.map((code) => {
            const d = depts[code];
            const snap = d.overview?.snapshot || {};
            const labsList = snap["Specialized Labs"] ? snap["Specialized Labs"].split(";") : [];
            return (
              <Card key={code} className="border shadow-sm bg-white overflow-hidden">
                <CardHeader className="border-b bg-slate-50 pb-3 flex flex-row items-center justify-between">
                  <CardTitle className="text-base font-bold text-slate-900 flex items-center gap-2">
                    <FlaskConical className="h-4 w-4 text-red-700" />
                    {d.name} ({code}) — Specialized Laboratories
                  </CardTitle>
                  <span className="text-xs font-mono bg-white border px-2 py-0.5 rounded text-slate-700">
                    {snap["Building"] || "Block A"}
                  </span>
                </CardHeader>
                <CardContent className="p-4 space-y-2.5">
                  {labsList.map((lab: string, i: number) => (
                    <div key={i} className="flex items-center justify-between p-2.5 rounded-lg border bg-slate-50/50">
                      <span className="text-xs font-semibold text-slate-800">{lab.trim()}</span>
                      <span className="text-[10px] font-mono px-2 py-0.5 bg-emerald-50 text-emerald-800 border border-emerald-200 rounded font-semibold">
                        Operational • 60 Terminals
                      </span>
                    </div>
                  ))}
                </CardContent>
              </Card>
            );
          })}
        </div>
      )}
    </div>
  );
}
