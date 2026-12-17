import React from "react";
import { useAuth } from "@/context/AuthContext";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import {
  User as UserIcon,
  Mail,
  Building2,
  ShieldCheck,
  GraduationCap,
  Briefcase,
  MapPin,
  Phone,
  BookOpen,
  Award,
  Clock,
  CheckCircle2,
  Layers,
} from "lucide-react";
import { CAMPUS_DATA } from "@/data/campusData";
import { ALL_STUDENTS } from "@/data/studentsData";

const DEPT_FULL_NAMES: Record<string, { name: string; block: string }> = {
  CSE: { name: "Computer Science & Engineering", block: "Block A (CS Wing)" },
  ECE: { name: "Electronics & Communication Engineering", block: "Block B (EC Wing)" },
  MECH: { name: "Mechanical Engineering", block: "Block C (Mech Wing)" },
  CIVIL: { name: "Civil Engineering", block: "Block D (Civil Wing)" },
  "Academic Affairs": { name: "Office of Academic Affairs", block: "Administrative Block" },
};

export default function ProfilePage() {
  const { user } = useAuth();
  const role = user?.role || "student";
  const deptCode = user?.department || "CSE";
  const deptInfo = DEPT_FULL_NAMES[deptCode] || {
    name: deptCode,
    block: "Main Academic Block",
  };

  // Match faculty record if role is faculty or coordinator
  const deptData = (CAMPUS_DATA.departments as Record<string, any>)?.[deptCode];
  const matchedFaculty = React.useMemo(() => {
    if (!deptData?.faculty) return null;
    const cleanName = (user?.full_name || "")
      .replace(/\(.*?\)/g, "")
      .replace(/^(Dr\.|Prof\.|Mr\.|Ms\.)\s*/i, "")
      .trim()
      .toLowerCase();
    return (
      deptData.faculty.find(
        (f: any) =>
          f.email?.toLowerCase() === user?.email?.toLowerCase() ||
          (cleanName && f.name?.toLowerCase().includes(cleanName.split(" ")[0]))
      ) || null
    );
  }, [deptData, user]);

  // Match student record if role is student
  const matchedStudent = React.useMemo(() => {
    if (role !== "student") return null;
    const cleanName = (user?.full_name || "").replace(/\(.*?\)/g, "").trim().toLowerCase();
    return (
      ALL_STUDENTS.find(
        (s) =>
          s.email.toLowerCase() === user?.email?.toLowerCase() ||
          (user?.division && s.department === deptCode && s.year === 3 && s.division === user.division) ||
          (cleanName && s.name.toLowerCase() === cleanName)
      ) || null
    );
  }, [role, user, deptCode]);

  const initials = (user?.full_name || "U")
    .replace(/^(Dr\.|Prof\.)\s*/i, "")
    .split(" ")
    .filter(Boolean)
    .slice(0, 2)
    .map((w) => w[0]?.toUpperCase())
    .join("");

  const roleDisplay: Record<string, { label: string; color: string }> = {
    admin: { label: "Campus Administrator (Dean Academics)", color: "bg-red-100 text-red-800 border-red-200" },
    coordinator: { label: "Head of Department (HOD) / Coordinator", color: "bg-blue-100 text-blue-800 border-blue-200" },
    faculty: { label: "Lecturer / Faculty Member", color: "bg-amber-100 text-amber-800 border-amber-200" },
    student: { label: "Undergraduate Student (B.E.)", color: "bg-emerald-100 text-emerald-800 border-emerald-200" },
  };

  const roleBadge = roleDisplay[role] || {
    label: role.toUpperCase(),
    color: "bg-slate-100 text-slate-800 border-slate-200",
  };

  return (
    <div className="space-y-6 max-w-5xl mx-auto">
      {/* Header Identity Card */}
      <Card className="border shadow-sm bg-white overflow-hidden">
        <div className="h-24 bg-gradient-to-r from-slate-900 via-slate-800 to-red-900" />
        <CardContent className="px-6 pb-6">
          <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4 -mt-10">
            <div className="flex items-end gap-4">
              <div className="w-20 h-20 rounded-2xl bg-red-800 text-white border-4 border-white shadow-md flex items-center justify-center text-2xl font-bold shrink-0">
                {initials || "AU"}
              </div>
              <div className="pt-2">
                <h1 className="text-2xl font-bold text-slate-900">{user?.full_name || "AURO User"}</h1>
                <div className="flex flex-wrap items-center gap-2 mt-1">
                  <span className={`px-2.5 py-0.5 rounded-full text-xs font-semibold border ${roleBadge.color}`}>
                    {roleBadge.label}
                  </span>
                  <span className="inline-flex items-center gap-1 text-xs text-emerald-700 font-semibold bg-emerald-50 px-2 py-0.5 rounded-full border border-emerald-200">
                    <CheckCircle2 className="h-3 w-3" /> Active Account
                  </span>
                </div>
              </div>
            </div>

            <div className="text-xs text-slate-500 font-mono bg-slate-50 px-3 py-2 rounded-lg border">
              User ID: <span className="font-bold text-slate-800">{user?.user_id || "usr-auro"}</span>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Two-Column Details */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Institutional Affiliation Card */}
        <Card className="border shadow-sm bg-white">
          <CardHeader className="border-b pb-3">
            <CardTitle className="text-base font-bold text-slate-900 flex items-center gap-2">
              <Building2 className="h-5 w-5 text-red-700" />
              Institutional Affiliation
            </CardTitle>
          </CardHeader>
          <CardContent className="p-5 space-y-3.5 text-sm">
            <div className="flex justify-between py-1.5 border-b border-slate-100">
              <span className="text-slate-500 text-xs font-medium">University</span>
              <span className="font-semibold text-slate-900 text-xs text-right">
                KLE Technological University
              </span>
            </div>
            <div className="flex justify-between py-1.5 border-b border-slate-100">
              <span className="text-slate-500 text-xs font-medium">Campus</span>
              <span className="font-semibold text-slate-900 text-xs text-right">
                Dr. M. S. Sheshgiri Campus, Belagavi
              </span>
            </div>
            <div className="flex justify-between py-1.5 border-b border-slate-100">
              <span className="text-slate-500 text-xs font-medium">Department / Unit</span>
              <span className="font-semibold text-slate-900 text-xs text-right">
                {deptInfo.name} ({deptCode})
              </span>
            </div>
            <div className="flex justify-between py-1.5 border-b border-slate-100">
              <span className="text-slate-500 text-xs font-medium">Assigned Campus Block</span>
              <span className="font-semibold text-slate-900 text-xs text-right flex items-center gap-1">
                <MapPin className="h-3.5 w-3.5 text-red-700" />
                {deptInfo.block}
              </span>
            </div>
            <div className="flex justify-between py-1.5">
              <span className="text-slate-500 text-xs font-medium">Academic Term</span>
              <span className="font-semibold text-slate-900 text-xs text-right">
                AY 2026–27 (Odd Semester)
              </span>
            </div>
          </CardContent>
        </Card>

        {/* Contact & Account Credentials Card */}
        <Card className="border shadow-sm bg-white">
          <CardHeader className="border-b pb-3">
            <CardTitle className="text-base font-bold text-slate-900 flex items-center gap-2">
              <UserIcon className="h-5 w-5 text-red-700" />
              Account & Contact Profile
            </CardTitle>
          </CardHeader>
          <CardContent className="p-5 space-y-3.5 text-sm">
            <div className="flex justify-between py-1.5 border-b border-slate-100">
              <span className="text-slate-500 text-xs font-medium flex items-center gap-1.5">
                <Mail className="h-3.5 w-3.5" /> Institutional Email
              </span>
              <span className="font-mono font-semibold text-blue-700 text-xs">{user?.email}</span>
            </div>
            <div className="flex justify-between py-1.5 border-b border-slate-100">
              <span className="text-slate-500 text-xs font-medium flex items-center gap-1.5">
                <ShieldCheck className="h-3.5 w-3.5" /> Access Scope
              </span>
              <span className="font-semibold text-slate-900 text-xs">
                {role === "admin"
                  ? "University-Wide (All 4 Departments)"
                  : role === "coordinator"
                  ? `Department-Isolated (${deptCode} Only)`
                  : role === "faculty"
                  ? `${deptCode} Teaching & Room Booking`
                  : `${deptCode} Student Cohort`}
              </span>
            </div>
            {matchedFaculty && (
              <>
                <div className="flex justify-between py-1.5 border-b border-slate-100">
                  <span className="text-slate-500 text-xs font-medium flex items-center gap-1.5">
                    <Briefcase className="h-3.5 w-3.5" /> Faculty Cabin
                  </span>
                  <span className="font-mono font-semibold text-slate-900 text-xs">
                    {matchedFaculty.office || "Faculty Cabin"}
                  </span>
                </div>
                <div className="flex justify-between py-1.5">
                  <span className="text-slate-500 text-xs font-medium flex items-center gap-1.5">
                    <Phone className="h-3.5 w-3.5" /> Intercom Ext
                  </span>
                  <span className="font-mono font-semibold text-slate-900 text-xs">
                    {matchedFaculty.phoneExt || "0831"}
                  </span>
                </div>
              </>
            )}
            {role === "admin" && (
              <div className="flex justify-between py-1.5">
                <span className="text-slate-500 text-xs font-medium flex items-center gap-1.5">
                  <Layers className="h-3.5 w-3.5" /> Governance Scope
                </span>
                <span className="font-semibold text-slate-900 text-xs">
                  3,680 Students • 128 Faculty • 24 Labs
                </span>
              </div>
            )}
            {role === "student" && (
              <div className="flex justify-between py-1.5">
                <span className="text-slate-500 text-xs font-medium flex items-center gap-1.5">
                  <GraduationCap className="h-3.5 w-3.5" /> USN
                </span>
                <span className="font-mono font-bold text-blue-700 text-xs">
                  {matchedStudent?.usn || (user?.division === "D" ? "2AU24CS181" : "2AU24CS001")}
                </span>
              </div>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Role-Specific Academic Card */}
      {(role === "faculty" || role === "coordinator") && (
        <Card className="border shadow-sm bg-white">
          <CardHeader className="border-b pb-3">
            <CardTitle className="text-base font-bold text-slate-900 flex items-center gap-2">
              <Award className="h-5 w-5 text-red-700" />
              Academic Designation & Workload Affiliation
            </CardTitle>
          </CardHeader>
          <CardContent className="p-5 grid grid-cols-1 md:grid-cols-3 gap-4 text-xs">
            <div className="p-3.5 rounded-xl bg-slate-50 border">
              <div className="text-slate-500 font-medium">Designation</div>
              <div className="text-sm font-bold text-slate-900 mt-1">
                {matchedFaculty?.designation ||
                  (role === "coordinator" ? `Professor & HOD (${deptCode})` : "Faculty / Lecturer")}
              </div>
            </div>
            <div className="p-3.5 rounded-xl bg-slate-50 border">
              <div className="text-slate-500 font-medium flex items-center gap-1">
                <Clock className="h-3.5 w-3.5" /> Weekly Load Cap
              </div>
              <div className="text-sm font-bold text-slate-900 mt-1">
                {matchedFaculty?.loadCap || "16"} Hours / Week
              </div>
            </div>
            <div className="p-3.5 rounded-xl bg-slate-50 border">
              <div className="text-slate-500 font-medium flex items-center gap-1">
                <BookOpen className="h-3.5 w-3.5" /> Specialization
              </div>
              <div className="text-sm font-bold text-slate-900 mt-1">
                {matchedFaculty?.specialization || `${deptCode} Core Curriculum & Labs`}
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {role === "student" && (
        <Card className="border shadow-sm bg-white">
          <CardHeader className="border-b pb-3">
            <CardTitle className="text-base font-bold text-slate-900 flex items-center gap-2">
              <GraduationCap className="h-5 w-5 text-red-700" />
              Student Cohort & Division Affiliation
            </CardTitle>
          </CardHeader>
          <CardContent className="p-5 grid grid-cols-1 sm:grid-cols-4 gap-4 text-xs">
            <div className="p-3.5 rounded-xl bg-slate-50 border">
              <div className="text-slate-500 font-medium">Program & Year</div>
              <div className="text-sm font-bold text-slate-900 mt-1">
                B.E. {deptCode} • Year {matchedStudent?.year || 3}
              </div>
            </div>
            <div className="p-3.5 rounded-xl bg-slate-50 border">
              <div className="text-slate-500 font-medium">Semester & Division</div>
              <div className="text-sm font-bold text-slate-900 mt-1">
                {matchedStudent?.semester || "Sem 5"} • Div {matchedStudent?.division || user?.division || "A"}
              </div>
            </div>
            <div className="p-3.5 rounded-xl bg-slate-50 border">
              <div className="text-slate-500 font-medium">Assigned Lab Batch</div>
              <div className="text-sm font-bold text-slate-900 mt-1">
                {matchedStudent?.labBatch || "Batch 1"}
              </div>
            </div>
            <div className="p-3.5 rounded-xl bg-slate-50 border">
              <div className="text-slate-500 font-medium">Home Classroom</div>
              <div className="text-sm font-bold text-slate-900 mt-1">
                {(matchedStudent?.division || user?.division) === "D" ? "AI Room (CS Wing)" : "Step Hall (Block A)"}
              </div>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
