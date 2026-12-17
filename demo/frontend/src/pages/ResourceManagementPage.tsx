import React, { useState } from "react";
import { useAuth } from "@/context/AuthContext";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { Users, Building, FlaskConical, Cpu, BookOpen, Layers, ShieldCheck } from "lucide-react";
import { CAMPUS_DATA } from "@/data/campusData";

type ResourceTab = "faculty" | "courses" | "facilities";

export default function ResourceManagementPage() {
  const { user } = useAuth();
  const isAdmin = user?.role === "admin";
  const userDept = user?.department || "CSE";

  // For HOD, locked to their department; for Admin, can choose All or specific
  const [selectedDept, setSelectedDept] = useState<string>(isAdmin ? "ALL" : userDept);
  const [activeTab, setActiveTab] = useState<ResourceTab>("faculty");

  const depts: Record<string, any> = CAMPUS_DATA.departments || {};
  const deptList = Object.keys(depts);

  // Aggregate or filter data
  let facultyList: any[] = [];
  let coursesList: any[] = [];

  if (selectedDept === "ALL") {
    deptList.forEach((d) => {
      facultyList.push(...(depts[d]?.faculty || []).map((f: any) => ({ ...f, dept: d })));
      coursesList.push(...(depts[d]?.courses || []).map((c: any) => ({ ...c, dept: d })));
    });
  } else {
    const d = depts[selectedDept] || depts["CSE"];
    facultyList = (d?.faculty || []).map((f: any) => ({ ...f, dept: selectedDept }));
    coursesList = (d?.courses || []).map((c: any) => ({ ...c, dept: selectedDept }));
  }

  return (
    <div className="space-y-6">
      {/* Header Banner */}
      <div className="bg-white p-6 rounded-xl border shadow-sm flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <span className="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-slate-100 text-slate-800">
              {isAdmin ? "Campus Master Directory" : `Department Resource Center (${selectedDept})`}
            </span>
            <span className="text-xs text-slate-500">• KLE Technological University</span>
          </div>
          <h1 className="text-2xl font-bold text-slate-900 mt-1">Resource & Facility Governance</h1>
          <p className="text-slate-600 text-sm">
            {isAdmin
              ? "Comprehensive directory of faculty, laboratories, and curriculum courses across all 4 engineering branches."
              : `Departmental inventory and faculty roster for ${depts[selectedDept]?.name || selectedDept}.`}
          </p>
        </div>

        {/* Department Switcher (Enabled for Admin, Locked for HOD) */}
        <div className="flex items-center gap-2">
          <span className="text-xs font-semibold text-slate-500 uppercase">Department:</span>
          {isAdmin ? (
            <select
              value={selectedDept}
              onChange={(e) => setSelectedDept(e.target.value)}
              className="border rounded-lg px-3 py-2 text-xs font-bold bg-slate-50 focus:bg-white"
            >
              <option value="ALL">All 4 Departments (Campus View)</option>
              {deptList.map((d) => (
                <option key={d} value={d}>
                  {d} - {depts[d]?.name}
                </option>
              ))}
            </select>
          ) : (
            <span className="px-3 py-1.5 rounded-lg text-xs font-bold bg-red-100 text-red-800 border border-red-200">
              {selectedDept} (Strictly Department Isolated)
            </span>
          )}
        </div>
      </div>

      {/* Resource Category Tabs */}
      <div className="flex border-b gap-3 text-sm">
        <button
          onClick={() => setActiveTab("faculty")}
          className={`pb-2.5 px-4 font-semibold border-b-2 transition flex items-center gap-2 ${
            activeTab === "faculty"
              ? "border-red-700 text-red-700"
              : "border-transparent text-slate-500 hover:text-slate-800"
          }`}
        >
          <Users className="h-4 w-4" /> Faculty Directory ({facultyList.length})
        </button>

        <button
          onClick={() => setActiveTab("courses")}
          className={`pb-2.5 px-4 font-semibold border-b-2 transition flex items-center gap-2 ${
            activeTab === "courses"
              ? "border-red-700 text-red-700"
              : "border-transparent text-slate-500 hover:text-slate-800"
          }`}
        >
          <BookOpen className="h-4 w-4" /> Academic Courses ({coursesList.length})
        </button>

        <button
          onClick={() => setActiveTab("facilities")}
          className={`pb-2.5 px-4 font-semibold border-b-2 transition flex items-center gap-2 ${
            activeTab === "facilities"
              ? "border-red-700 text-red-700"
              : "border-transparent text-slate-500 hover:text-slate-800"
          }`}
        >
          <FlaskConical className="h-4 w-4" /> Buildings & Specialized Labs
        </button>
      </div>

      {/* Tab Content */}
      {activeTab === "faculty" && (
        <Card className="border bg-white shadow-sm">
          <CardHeader className="border-b pb-3">
            <CardTitle className="text-base font-bold text-slate-900">
              Teaching Faculty Directory {selectedDept !== "ALL" ? `• Department of ${selectedDept}` : "• All Departments"}
            </CardTitle>
          </CardHeader>
          <CardContent className="p-0">
            <Table>
              <TableHeader>
                <TableRow className="bg-slate-50">
                  <TableHead className="font-semibold text-xs">Faculty Member</TableHead>
                  <TableHead className="font-semibold text-xs">Department</TableHead>
                  <TableHead className="font-semibold text-xs">Designation</TableHead>
                  <TableHead className="font-semibold text-xs">Specialization</TableHead>
                  <TableHead className="font-semibold text-xs">Email Address</TableHead>
                  <TableHead className="font-semibold text-xs">Cabin / Office</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {facultyList.map((f, idx) => (
                  <TableRow key={idx} className="hover:bg-slate-50/50">
                    <TableCell className="font-semibold text-xs text-slate-900">{f.name}</TableCell>
                    <TableCell>
                      <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-slate-100 text-slate-700">
                        {f.dept}
                      </span>
                    </TableCell>
                    <TableCell className="text-xs text-slate-700">{f.designation}</TableCell>
                    <TableCell className="text-xs text-slate-600">{f.specialization || "Engineering Core"}</TableCell>
                    <TableCell className="font-mono text-xs text-blue-700">{f.email}</TableCell>
                    <TableCell className="text-xs text-slate-500">{f.office || "Faculty Block"}</TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </CardContent>
        </Card>
      )}

      {activeTab === "courses" && (
        <Card className="border bg-white shadow-sm">
          <CardHeader className="border-b pb-3">
            <CardTitle className="text-base font-bold text-slate-900">
              Curriculum Courses {selectedDept !== "ALL" ? `• Department of ${selectedDept}` : "• Campus-Wide"}
            </CardTitle>
          </CardHeader>
          <CardContent className="p-0">
            <Table>
              <TableHeader>
                <TableRow className="bg-slate-50">
                  <TableHead className="font-semibold text-xs">Course Code</TableHead>
                  <TableHead className="font-semibold text-xs">Course Title</TableHead>
                  <TableHead className="font-semibold text-xs">Department</TableHead>
                  <TableHead className="font-semibold text-xs">Credits</TableHead>
                  <TableHead className="font-semibold text-xs">Session Type</TableHead>
                  <TableHead className="font-semibold text-xs">Semester</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {coursesList.map((c, idx) => (
                  <TableRow key={idx} className="hover:bg-slate-50/50">
                    <TableCell className="font-mono text-xs font-bold text-slate-900">{c.code}</TableCell>
                    <TableCell className="font-semibold text-xs text-slate-800">{c.title}</TableCell>
                    <TableCell>
                      <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-slate-100 text-slate-700">
                        {c.dept}
                      </span>
                    </TableCell>
                    <TableCell className="text-xs text-slate-600 font-medium">{c.credits}</TableCell>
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

      {activeTab === "facilities" && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {(selectedDept === "ALL" ? deptList : [selectedDept]).map((dCode) => {
            const d = depts[dCode];
            const snap = d?.overview?.snapshot || {};
            return (
              <Card key={dCode} className="border bg-white shadow-sm p-5 space-y-3">
                <div className="flex items-center justify-between border-b pb-2">
                  <h3 className="font-bold text-slate-900 text-base">{d?.name} ({dCode})</h3>
                  <span className="text-xs bg-red-100 text-red-800 font-bold px-2 py-0.5 rounded">
                    {snap["Building"] || "Engineering Complex"}
                  </span>
                </div>
                <div className="text-xs space-y-1.5 text-slate-600">
                  <div className="flex justify-between">
                    <span className="text-slate-500">Lecture Classrooms:</span>
                    <span className="font-semibold text-slate-800">{snap["Classrooms"] || "12 Classrooms"}</span>
                  </div>
                  <div>
                    <span className="text-slate-500 block mb-1">Specialized Lab Facilities:</span>
                    <p className="bg-slate-50 p-2.5 rounded border text-[11px] leading-relaxed text-slate-700">
                      {snap["Specialized Labs"] || "Specialized engineering research and computing laboratories"}
                    </p>
                  </div>
                </div>
              </Card>
            );
          })}
        </div>
      )}
    </div>
  );
}
