import React, { useState, useEffect, useCallback } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "@/context/AuthContext";
import { api } from "@/services/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { 
  Calendar, Building, Users, BookOpen, 
  Download, Printer, CheckCircle, Info, Filter, Sparkles, Layers,
  XCircle, Unlock, RotateCcw, CalendarX, Plus
} from "lucide-react";
import { 
  KLE_TIMETABLE_ENTRIES 
} from "@/data/timetableData";
import { 
  MASTER_TIMETABLES, MasterScheduleEntry 
} from "@/data/allTimetables";

export default function TimetableManagementPage() {
  const { user } = useAuth();
  const navigate = useNavigate();
  const isAdmin = user?.role === "admin";
  const isFaculty = user?.role === "faculty";
  const userDept = (user?.department as "CSE" | "ECE" | "MECH" | "CIVIL") || "CSE";

  // State
  const [selectedDept, setSelectedDept] = useState<"CSE" | "ECE" | "MECH" | "CIVIL">(userDept);
  const [selectedYear, setSelectedYear] = useState<"Y1" | "Y2" | "Y3" | "Y4">("Y3");
  const initialDiv = (user?.role === "student" && user?.division) ? (user.division as "A" | "B" | "C" | "D") : "A";
  const [selectedDiv, setSelectedDiv] = useState<"A" | "B" | "C" | "D">(initialDiv);

  const todayISO = new Date().toISOString().split("T")[0];
  const [selectedDate, setSelectedDate] = useState<string>(todayISO);
  const [mongoEntries, setMongoEntries] = useState<any[]>([]);
  const [liveBookings, setLiveBookings] = useState<any[]>([]);

  // Live MongoDB state for cancelled / rebooked classes
  const [cancelledClasses, setCancelledClasses] = useState<any[]>([]);
  const [cancelTarget, setCancelTarget] = useState<any | null>(null);
  const [cancelDate, setCancelDate] = useState(todayISO);
  const [cancelReason, setCancelReason] = useState("Faculty Out of Station / Official Duty");
  const [statusBanner, setStatusBanner] = useState<string | null>(null);

  const selectedDayName = (() => {
    const dt = new Date(selectedDate + "T00:00:00");
    const names = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];
    return names[dt.getDay()] || "";
  })();

  const fetchLiveTimetableState = useCallback(async () => {
    try {
      const [ttRes, cRes, bRes] = await Promise.all([
        api.getTimetables({ department: selectedDept, year: selectedYear, division: selectedDiv }),
        api.getCancelledClasses({ department: selectedDept }),
        api.getBookings({ department: selectedDept, limit: 200 }),
      ]);
      if (Array.isArray(ttRes) && ttRes.length > 0) {
        setMongoEntries(ttRes);
      }
      if (cRes?.cancelled_classes) {
        setCancelledClasses(cRes.cancelled_classes);
      }
      if (bRes?.bookings) {
        setLiveBookings(bRes.bookings);
      }
    } catch {
      // ignore transient error
    }
  }, [selectedDept, selectedYear, selectedDiv]);

  useEffect(() => {
    fetchLiveTimetableState();
    const timer = setInterval(fetchLiveTimetableState, 5000);
    return () => clearInterval(timer);
  }, [fetchLiveTimetableState]);

  const facultyFirstToken = (user?.full_name || "")
    .replace(/\(.*?\)/g, "")
    .replace(/^(Dr\.|Prof\.|Mr\.|Ms\.)\s*/i, "")
    .trim()
    .toLowerCase()
    .split(" ")[0] || "";

  const handleConfirmCancelFromTimetable = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!cancelTarget) return;
    try {
      await api.cancelScheduledClass({
        entry_id: cancelTarget.id,
        day: cancelTarget.day,
        date: cancelDate,
        time_slot: cancelTarget.time,
        room: cancelTarget.room,
        building: cancelTarget.building || "Block A",
        code: cancelTarget.code,
        subject: cancelTarget.subject,
        division: cancelTarget.division || selectedDiv,
        batch: cancelTarget.batch || null,
        department: selectedDept,
        cancelled_by: user?.full_name || "Faculty Member",
        cancelled_by_email: user?.email || "",
        reason: cancelReason,
      });
      await fetchLiveTimetableState();
      setStatusBanner(
        `Cancelled ${cancelTarget.code} for ${selectedDept} Div ${cancelTarget.division || selectedDiv} on ${cancelDate}. Room "${cancelTarget.room}" is now open for other lecturers and students, HOD, and Admin have been notified in real time.`
      );
      setTimeout(() => setStatusBanner(null), 6000);
    } catch (err: any) {
      alert(err?.response?.data?.detail || "Failed to cancel class in MongoDB.");
    } finally {
      setCancelTarget(null);
    }
  };

  const handleRestoreFromTimetable = async (cancelledId: string) => {
    try {
      await api.restoreScheduledClass(cancelledId);
      await fetchLiveTimetableState();
      setStatusBanner("Class restored to active timetable and division notified in real time.");
      setTimeout(() => setStatusBanner(null), 4000);
    } catch (err: any) {
      alert(err?.response?.data?.detail || "Cannot restore class.");
    }
  };

  const deptNames: Record<string, string> = {
    CSE: "Computer Science & Engineering",
    ECE: "Electronics & Communication Engineering",
    MECH: "Mechanical Engineering",
    CIVIL: "Civil Engineering"
  };

  const yearSemLabels: Record<string, { sem: string; label: string }> = {
    Y1: { sem: "Semester 1", label: "1st Year (B.E.)" },
    Y2: { sem: "Semester 3", label: "2nd Year (B.E.)" },
    Y3: { sem: "Semester 5", label: "3rd Year (B.E.)" },
    Y4: { sem: "Semester 7", label: "4th Year (B.E.)" },
  };

  const hallNamesCSE_Y3: Record<string, string> = {
    A: "Step Hall (Capacity 120, Block A)",
    B: "Lecture Hall MB-204 (Capacity 90, Block A 2nd Floor)",
    C: "Lecture Hall MB-208 (Capacity 90, Block A 2nd Floor)",
    D: "AI Specialization Room (Capacity 80, CS Wing 1st Floor)"
  };

  const days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];

  // Retrieve schedule entries from MongoDB (with local fallback if offline)
  const getCohortEntries = () => {
    if (mongoEntries.length > 0) {
      return mongoEntries;
    }
    if (selectedDept === "CSE" && selectedYear === "Y3") {
      return KLE_TIMETABLE_ENTRIES.filter(e => e.division === selectedDiv);
    }
    const entries = (MASTER_TIMETABLES as MasterScheduleEntry[]).filter(
      e => e.department === selectedDept && e.year === selectedYear && e.division === selectedDiv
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

  const currentEntries = getCohortEntries();

  // Extract distinct subjects and faculty for this cohort
  const subjectMap = new Map<string, { code: string; subject: string; faculty: string; type: string; room: string }>();
  currentEntries.forEach(e => {
    if (!subjectMap.has(e.code)) {
      subjectMap.set(e.code, {
        code: e.code,
        subject: e.subject,
        faculty: e.faculty,
        type: e.type,
        room: e.room
      });
    }
  });
  const subjectList = Array.from(subjectMap.values());

  const isCSE_Y3 = selectedDept === "CSE" && selectedYear === "Y3";

  return (
    <div className="space-y-6">
      {/* Official Header Banner */}
      <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div className="flex items-center gap-4">
            <div className="w-12 h-12 rounded-xl bg-red-700 flex items-center justify-center font-bold text-white text-2xl shadow">
              Q
            </div>
            <div>
              <div className="text-xs font-bold text-red-700 uppercase tracking-wider">
                KLE Technological University • Dr. M. S. Sheshgiri Campus, Belagavi
              </div>
              <h1 className="text-xl md:text-2xl font-bold text-slate-900">
                Department of {deptNames[selectedDept]}
              </h1>
              <p className="text-xs text-slate-500">
                ACADEMIC MASTER TIME-TABLE • {yearSemLabels[selectedYear].label} — {yearSemLabels[selectedYear].sem} (ODD Semester 2026-27)
              </p>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            {isCSE_Y3 && (
              <span className="px-2.5 py-1 bg-amber-50 border border-amber-200 text-amber-800 rounded-lg text-xs font-semibold flex items-center gap-1.5">
                <Sparkles className="h-3.5 w-3.5 text-amber-600" /> Official KLE Tech Tentative Timetable
              </span>
            )}
            <span className="px-3 py-1 bg-slate-100 border text-slate-700 rounded-lg text-xs font-semibold">
              Venue: {isCSE_Y3 ? hallNamesCSE_Y3[selectedDiv] : `${selectedDept} Lecture Hall / Labs`}
            </span>
          </div>
        </div>

        {/* Multi-Tier Filter Controls: Department, Year, Division */}
        <div className="mt-6 pt-5 border-t border-slate-200 space-y-4">
          {/* Department Selection (For Admin: all depts; for HOD: isolated to their dept) */}
          <div className="flex flex-wrap items-center gap-3">
            <span className="text-xs font-bold uppercase tracking-wider text-slate-500 w-24">Department:</span>
            {isAdmin ? (
              <div className="flex flex-wrap gap-2">
                {(["CSE", "ECE", "MECH", "CIVIL"] as const).map((d) => (
                  <button
                    key={d}
                    onClick={() => setSelectedDept(d)}
                    className={`px-3 py-1.5 rounded-lg text-xs font-bold transition cursor-pointer ${
                      selectedDept === d
                        ? "bg-slate-900 text-white shadow-sm"
                        : "bg-slate-100 text-slate-700 hover:bg-slate-200"
                    }`}
                  >
                    {d} ({deptNames[d]})
                  </button>
                ))}
              </div>
            ) : (
              <div className="flex items-center gap-2">
                <span className="px-3 py-1 bg-red-100 border border-red-200 text-red-800 font-bold text-xs rounded-lg">
                  {selectedDept} — {deptNames[selectedDept]}
                </span>
                <span className="text-[11px] text-slate-500">
                  (Strictly Scoped to {selectedDept} Department Authority)
                </span>
              </div>
            )}
          </div>

          {/* Year & Semester Selector */}
          <div className="flex flex-wrap items-center gap-3">
            <span className="text-xs font-bold uppercase tracking-wider text-slate-500 w-24">Academic Year:</span>
            <div className="flex flex-wrap gap-2">
              {(["Y1", "Y2", "Y3", "Y4"] as const).map((y) => (
                <button
                  key={y}
                  onClick={() => setSelectedYear(y)}
                  className={`px-3.5 py-1.5 rounded-lg text-xs font-bold transition cursor-pointer flex items-center gap-1.5 ${
                    selectedYear === y
                      ? "bg-red-700 text-white shadow-sm"
                      : "bg-slate-100 text-slate-700 hover:bg-slate-200"
                  }`}
                >
                  <Calendar className="h-3.5 w-3.5" />
                  {yearSemLabels[y].label}
                  <span className={`text-[10px] px-1.5 py-0.2 rounded font-normal ${
                    selectedYear === y ? "bg-red-800 text-red-100" : "bg-white text-slate-600 border"
                  }`}>
                    {yearSemLabels[y].sem}
                  </span>
                </button>
              ))}
            </div>
          </div>

          {/* Division Selector (Strictly 4 Divisions: A, B, C, D) */}
          <div className="flex flex-wrap items-center gap-3">
            <span className="text-xs font-bold uppercase tracking-wider text-slate-500 w-24">Division:</span>
            <div className="flex flex-wrap gap-2">
              {(["A", "B", "C", "D"] as const).map((div) => (
                <button
                  key={div}
                  onClick={() => setSelectedDiv(div)}
                  className={`px-4 py-1.5 rounded-lg text-xs font-bold transition cursor-pointer flex items-center gap-1.5 ${
                    selectedDiv === div
                      ? "bg-slate-800 text-white shadow-sm"
                      : "bg-slate-100 text-slate-700 hover:bg-slate-200"
                  }`}
                >
                  Section {div}
                  {isCSE_Y3 && (
                    <span className="text-[10px] text-slate-300">
                      ({div === "A" ? "Step Hall" : div === "B" ? "MB-204" : div === "C" ? "MB-208" : "AI Room"})
                    </span>
                  )}
                </button>
              ))}
            </div>

            <div className="ml-auto flex flex-wrap items-center gap-3 text-xs">
              <div className="flex items-center gap-2 bg-slate-50 border rounded-lg px-2.5 py-1">
                <span className="font-bold text-slate-600">Live Date:</span>
                <input
                  type="date"
                  value={selectedDate}
                  onChange={(e) => {
                    setSelectedDate(e.target.value);
                    setCancelDate(e.target.value);
                  }}
                  className="bg-transparent text-slate-900 font-semibold focus:outline-none"
                />
                <span className="px-1.5 py-0.5 rounded bg-red-100 text-red-800 font-bold text-[10px]">
                  {selectedDayName}
                </span>
              </div>
              <span className="text-slate-500 flex items-center gap-1.5">
                <span className="w-2.5 h-2.5 rounded-full bg-emerald-500 inline-block"></span>
                Live MongoDB Sync
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Grid Timetable Table */}
      <Card className="bg-white border shadow-sm overflow-hidden">
        <CardHeader className="bg-slate-50/80 border-b py-3 px-6 flex flex-row items-center justify-between">
          <CardTitle className="text-sm font-bold text-slate-800 flex items-center gap-2">
            <Calendar className="h-4 w-4 text-red-700" />
            Weekly Academic Master Schedule — {deptNames[selectedDept]} • {yearSemLabels[selectedYear].label} ({yearSemLabels[selectedYear].sem}) • Section {selectedDiv}
          </CardTitle>
          <div className="text-xs text-slate-500 font-mono">
            Total Sessions: {currentEntries.length}
          </div>
        </CardHeader>
        <CardContent className="p-0 overflow-x-auto">
          <table className="w-full text-xs border-collapse">
            <thead>
              <tr className="bg-slate-100 text-slate-700 border-b">
                <th className="py-3 px-4 text-left font-bold w-16 border-r">Day</th>
                <th className="py-3 px-3 text-center font-bold border-r">08.00 - 09.00</th>
                <th className="py-3 px-3 text-center font-bold border-r">09.00 - 10.00</th>
                <th className="py-3 px-2 text-center font-bold bg-amber-50/70 text-amber-800 border-r w-12 text-[10px]">
                  Break<br/>(30m)
                </th>
                <th className="py-3 px-3 text-center font-bold border-r">10.30 - 11.30</th>
                <th className="py-3 px-3 text-center font-bold border-r">11.30 - 12.30</th>
                <th className="py-3 px-2 text-center font-bold bg-amber-50/70 text-amber-800 border-r w-14 text-[10px]">
                  Lunch<br/>(60m)
                </th>
                <th className="py-3 px-3 text-center font-bold border-r">01.30 - 02.30</th>
                <th className="py-3 px-3 text-center font-bold border-r">02.30 - 03.30</th>
                <th className="py-3 px-3 text-center font-bold">03.30 - 04.30 / 05.30</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              {days.map((day) => {
                const daySessions = currentEntries.filter(e => e.day === day);
                
                // Helper to match session by time substring
                const getSession = (timeStart: string) => {
                  return daySessions.find(e => e.time.startsWith(timeStart));
                };

                const p1 = getSession("08:00") || getSession("08.00");
                const p2 = getSession("09:00") || getSession("09.00");
                const p3 = getSession("10:30") || getSession("10.30");
                const p4 = getSession("11:30") || getSession("11.30");
                const pAfternoon = getSession("01:30") || getSession("01.30");

                const dayBookings =
                  day === selectedDayName
                    ? liveBookings.filter(
                        (b) =>
                          b.date === selectedDate &&
                          b.status === "Auto-Approved" &&
                          (b.division || "A").toUpperCase() === selectedDiv
                      )
                    : [];

                const findBookedSlot = (timeStart: string) => {
                  const norm = timeStart.replace(".", ":");
                  return dayBookings.find((b) => (b.time_slot || "").startsWith(norm));
                };

                const renderCell = (session: any, timeStartKey?: string) => {
                  const extraBooking = timeStartKey ? findBookedSlot(timeStartKey) : null;
                  if (!session && extraBooking) {
                    return (
                      <div className="p-2 rounded border bg-indigo-50 border-indigo-300 text-indigo-950 text-left leading-tight">
                        <div className="font-bold flex items-center justify-between">
                          <span>BOOKED</span>
                          <span className="text-[9px] px-1 bg-indigo-200 text-indigo-900 rounded font-bold">
                            {extraBooking.priority}
                          </span>
                        </div>
                        <div className="text-[11px] font-semibold truncate mt-0.5">{extraBooking.course}</div>
                        <div className="text-[10px] text-indigo-800 mt-0.5">{extraBooking.faculty_name}</div>
                        <div className="text-[9px] text-slate-600 font-mono mt-0.5">{extraBooking.facility}</div>
                      </div>
                    );
                  }
                  if (!session) return <span className="text-slate-300 italic">-</span>;
                  const isLab = session.type === "lab";
                  const isProject = session.type === "project";
                  const isTraining = session.type === "training";

                  const cancelledRec = cancelledClasses.find(
                    (c) => c.entry_id === session.id && c.date === selectedDate
                  );
                  const isMine =
                    isFaculty &&
                    facultyFirstToken &&
                    session.faculty?.toLowerCase().includes(facultyFirstToken);

                  if (cancelledRec) {
                    if (cancelledRec.rebooked_by) {
                      return (
                        <div className="p-2 rounded border bg-sky-50 border-sky-300 text-sky-950 text-left leading-tight">
                          <div className="font-bold flex items-center justify-between">
                            <span>REBOOKED</span>
                            <span className="text-[9px] px-1 bg-sky-200 text-sky-900 rounded font-semibold">
                              {cancelledRec.date}
                            </span>
                          </div>
                          <div className="text-[11px] font-semibold truncate mt-0.5">
                            {cancelledRec.rebooked_course || "Extra Session"}
                          </div>
                          <div className="text-[10px] text-sky-800 mt-0.5">
                            By {cancelledRec.rebooked_by}
                          </div>
                          <div className="text-[9px] text-slate-500 font-mono mt-0.5">{session.room}</div>
                        </div>
                      );
                    }

                    const cancelledByMe =
                      cancelledRec.cancelled_by_email === user?.email ||
                      cancelledRec.cancelled_by === user?.full_name;

                    return (
                      <div className="p-2 rounded border bg-amber-50 border-amber-300 text-amber-950 text-left leading-tight">
                        <div className="font-bold flex items-center justify-between text-red-800">
                          <span className="line-through">{session.code}</span>
                          <span className="text-[9px] px-1 bg-amber-200 text-amber-900 rounded font-bold flex items-center gap-0.5">
                            <Unlock className="h-2.5 w-2.5" /> OPEN
                          </span>
                        </div>
                        <div className="text-[10px] text-amber-900 font-semibold mt-0.5">
                          Cancelled ({cancelledRec.date})
                        </div>
                        <div className="text-[9px] text-amber-800 truncate">{cancelledRec.reason}</div>
                        {isFaculty && (
                          <div className="mt-1.5">
                            {cancelledByMe ? (
                              <button
                                onClick={() => handleRestoreFromTimetable(cancelledRec.id)}
                                className="w-full py-1 px-1.5 bg-white hover:bg-slate-100 border border-amber-300 rounded text-[10px] font-semibold text-slate-800 flex items-center justify-center gap-1 cursor-pointer"
                              >
                                <RotateCcw className="h-2.5 w-2.5" /> Restore
                              </button>
                            ) : (
                              <button
                                onClick={() => navigate(`/booking?claim=${cancelledRec.id}`)}
                                className="w-full py-1 px-1.5 bg-amber-600 hover:bg-amber-700 text-white rounded text-[10px] font-semibold flex items-center justify-center gap-1 cursor-pointer"
                              >
                                <Plus className="h-2.5 w-2.5" /> Book This Slot
                              </button>
                            )}
                          </div>
                        )}
                      </div>
                    );
                  }

                  return (
                    <div className={`p-2 rounded border text-left leading-tight ${
                      isLab ? "bg-blue-50 border-blue-200 text-blue-900" :
                      isProject ? "bg-purple-50 border-purple-200 text-purple-900" :
                      isTraining ? "bg-amber-50 border-amber-200 text-amber-900" :
                      "bg-emerald-50/60 border-emerald-200 text-emerald-950"
                    }`}>
                      <div className="font-bold flex items-center justify-between">
                        <span>{session.code}</span>
                        {isLab && <span className="text-[9px] px-1 bg-blue-200 text-blue-800 rounded font-semibold">LAB</span>}
                      </div>
                      <div className="text-[11px] font-medium text-slate-800 truncate">{session.subject}</div>
                      <div className="text-[10px] text-slate-500 mt-0.5">{session.faculty}</div>
                      {session.room && (
                        <div className="text-[9px] text-slate-400 font-mono mt-0.5">{session.room}</div>
                      )}
                      {session.batch && (
                        <div className="text-[9px] text-blue-700 font-medium">{session.batch}</div>
                      )}
                      {isMine && (
                        <button
                          onClick={() => setCancelTarget(session)}
                          className="mt-1.5 w-full py-1 px-1.5 bg-white hover:bg-red-50 border border-red-200 rounded text-[10px] font-semibold text-red-700 flex items-center justify-center gap-1 cursor-pointer transition"
                        >
                          <XCircle className="h-2.5 w-2.5" /> Cancel Class
                        </button>
                      )}
                    </div>
                  );
                };

                return (
                  <tr key={day} className={`transition ${day === selectedDayName ? "bg-red-50/40" : "hover:bg-slate-50/80"}`}>
                    <td className="py-3 px-4 font-bold text-slate-900 bg-slate-50 border-r">
                      <div>{day}</div>
                      {day === selectedDayName && (
                        <span className="text-[9px] px-1.5 py-0.5 rounded bg-red-700 text-white font-bold uppercase">
                          Selected
                        </span>
                      )}
                    </td>
                    <td className="py-2 px-2 text-center border-r align-top w-40">{renderCell(p1, "08:00")}</td>
                    <td className="py-2 px-2 text-center border-r align-top w-40">{renderCell(p2, "09:00")}</td>
                    <td className="py-2 px-1 text-center bg-amber-50/40 border-r text-[10px] text-amber-800/60 font-semibold align-middle">
                      BREAK
                    </td>
                    <td className="py-2 px-2 text-center border-r align-top w-40">{renderCell(p3, "10:30")}</td>
                    <td className="py-2 px-2 text-center border-r align-top w-40">{renderCell(p4, "11:30")}</td>
                    <td className="py-2 px-1 text-center bg-amber-50/40 border-r text-[10px] text-amber-800/60 font-semibold align-middle">
                      LUNCH
                    </td>
                    <td colSpan={3} className="py-2 px-2 text-center align-top">
                      {pAfternoon || findBookedSlot("01:30") ? (
                        <div className="w-full">
                          {renderCell(pAfternoon, "01:30")}
                        </div>
                      ) : (
                        <div className="text-slate-300 text-xs italic py-4">Tutorial / Self-Study / Project Lab</div>
                      )}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </CardContent>
      </Card>

      {/* Course Subject & Faculty Directory */}
      <Card className="bg-white border shadow-sm">
        <CardHeader className="bg-slate-50/80 border-b py-3 px-6">
          <CardTitle className="text-sm font-bold text-slate-800 flex items-center gap-2">
            <BookOpen className="h-4 w-4 text-red-700" />
            Curriculum Courses & Faculty Allotments — {deptNames[selectedDept]} {yearSemLabels[selectedYear].label} (Section {selectedDiv})
          </CardTitle>
        </CardHeader>
        <CardContent className="p-4">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
            {subjectList.map((sub, idx) => (
              <div key={idx} className="p-3 rounded-lg border border-slate-200 bg-slate-50/50 flex flex-col justify-between">
                <div>
                  <div className="flex items-center justify-between mb-1">
                    <span className="font-mono text-xs font-bold text-red-800 bg-red-50 px-1.5 py-0.5 rounded border border-red-200">
                      {sub.code}
                    </span>
                    <span className="text-[10px] text-slate-500 font-medium">
                      {sub.type === "lab" ? "Laboratory Practical" : "Theory Session"}
                    </span>
                  </div>
                  <h4 className="text-xs font-bold text-slate-900 leading-tight">{sub.subject}</h4>
                </div>
                <div className="mt-2 pt-2 border-t border-slate-200 text-[11px] text-slate-600 flex items-center justify-between">
                  <div className="flex items-center gap-1.5 truncate">
                    <Users className="h-3 w-3 text-slate-400 shrink-0" />
                    <span className="font-medium text-slate-800 truncate">{sub.faculty}</span>
                  </div>
                  {sub.room && (
                    <span className="text-[10px] font-mono text-slate-500 bg-white px-1.5 py-0.5 rounded border">
                      {sub.room}
                    </span>
                  )}
                </div>
              </div>
            ))}
          </div>

          {/* Official Signatures Bar */}
          <div className="mt-6 pt-6 border-t border-slate-200 grid grid-cols-2 md:grid-cols-4 gap-4 text-center">
            <div className="p-2.5 bg-slate-50 rounded-lg border">
              <div className="text-[10px] text-slate-500 uppercase font-semibold">Prepared By</div>
              <div className="text-xs font-bold text-slate-800 mt-0.5">Dr. Priyanka Gavade</div>
              <div className="text-[10px] text-slate-500">Timetable Officer ({selectedDept})</div>
            </div>
            <div className="p-2.5 bg-slate-50 rounded-lg border">
              <div className="text-[10px] text-slate-500 uppercase font-semibold">Approved By (HOD)</div>
              <div className="text-xs font-bold text-slate-800 mt-0.5">
                {selectedDept === "CSE" ? "Dr. Rajashri Khanai" :
                 selectedDept === "ECE" ? "Dr. Suresh R. Hebbar" :
                 selectedDept === "MECH" ? "Dr. Anand V. Desai" : "Dr. Meena S. Joshi"}
              </div>
              <div className="text-[10px] text-slate-500">Head of Department</div>
            </div>
            <div className="p-2.5 bg-slate-50 rounded-lg border">
              <div className="text-[10px] text-slate-500 uppercase font-semibold">Approved By (Dean)</div>
              <div className="text-xs font-bold text-slate-800 mt-0.5">Dr. Praveen A. Ghorpade</div>
              <div className="text-[10px] text-slate-500">Dean Academics</div>
            </div>
            <div className="p-2.5 bg-slate-50 rounded-lg border">
              <div className="text-[10px] text-slate-500 uppercase font-semibold">Approved By (Principal)</div>
              <div className="text-xs font-bold text-slate-800 mt-0.5">Dr. S. F. Patil</div>
              <div className="text-[10px] text-slate-500">Principal</div>
            </div>
          </div>
        </CardContent>
      </Card>

      {statusBanner && (
        <div className="flex items-center gap-2 p-4 bg-emerald-50 border border-emerald-200 text-emerald-900 rounded-lg text-sm">
          <CheckCircle className="h-5 w-5 text-emerald-600 shrink-0" />
          <span>{statusBanner}</span>
        </div>
      )}

      {/* Cancel Scheduled Class Modal */}
      {cancelTarget && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4">
          <div className="bg-white rounded-xl max-w-md w-full p-6 shadow-2xl border">
            <div className="flex items-center justify-between border-b pb-3 mb-4">
              <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2">
                <CalendarX className="h-5 w-5 text-red-700" /> Cancel Scheduled Class
              </h2>
              <button
                onClick={() => setCancelTarget(null)}
                className="text-slate-400 hover:text-slate-600 text-xl font-bold cursor-pointer"
              >
                &times;
              </button>
            </div>

            <div className="p-3 rounded-lg bg-slate-50 border text-xs mb-4 space-y-1">
              <div className="font-bold text-slate-900">
                {cancelTarget.code} — {cancelTarget.subject}
              </div>
              <div className="text-slate-600">
                {selectedDept} • Div {cancelTarget.division || selectedDiv} • {cancelTarget.day} ({cancelTarget.time}) • {cancelTarget.room}
              </div>
            </div>

            <form onSubmit={handleConfirmCancelFromTimetable} className="space-y-4 text-xs">
              <div>
                <label className="block font-semibold text-slate-700 mb-1">Effective Date</label>
                <input
                  type="date"
                  value={cancelDate}
                  onChange={(e) => setCancelDate(e.target.value)}
                  className="w-full border rounded-lg p-2.5 bg-slate-50 focus:bg-white"
                  required
                />
              </div>

              <div>
                <label className="block font-semibold text-slate-700 mb-1">Cancellation Reason</label>
                <select
                  value={cancelReason}
                  onChange={(e) => setCancelReason(e.target.value)}
                  className="w-full border rounded-lg p-2.5 bg-slate-50 focus:bg-white"
                >
                  <option value="Faculty Out of Station / Official Duty">Faculty Out of Station / Official Duty</option>
                  <option value="Attending Conference / Workshop">Attending Conference / Workshop</option>
                  <option value="Session Rescheduled to Laboratory">Session Rescheduled to Laboratory</option>
                  <option value="Class Covered in Extra Hours">Class Covered in Extra Hours</option>
                  <option value="Personal / Medical Leave">Personal / Medical Leave</option>
                </select>
              </div>

              <div className="pt-2 flex justify-end gap-2 border-t">
                <button
                  type="button"
                  onClick={() => setCancelTarget(null)}
                  className="px-4 py-2 border rounded-lg text-slate-600 hover:bg-slate-50 font-medium cursor-pointer"
                >
                  Keep Class
                </button>
                <button
                  type="submit"
                  className="px-4 py-2 bg-red-800 hover:bg-red-900 text-white rounded-lg font-semibold cursor-pointer"
                >
                  Cancel & Release Slot
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
