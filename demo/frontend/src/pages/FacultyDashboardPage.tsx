import React, { useEffect, useState, useCallback } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "@/context/AuthContext";
import { api } from "@/services/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import {
  Calendar,
  Bell,
  BookOpen,
  Clock,
  MapPin,
  Unlock,
  XCircle,
  RotateCcw,
  CalendarX,
  CheckCircle2,
} from "lucide-react";

export default function FacultyDashboardPage() {
  const { user } = useAuth();
  const deptCode = user?.department || "CSE";
  const todayISO = new Date().toISOString().split("T")[0];

  const [myClasses, setMyClasses] = useState<any[]>([]);
  const [cancelledClasses, setCancelledClasses] = useState<any[]>([]);
  const [notifications, setNotifications] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  const [cancelTarget, setCancelTarget] = useState<any | null>(null);
  const [cancelDate, setCancelDate] = useState(todayISO);
  const [cancelReason, setCancelReason] = useState("Faculty Out of Station / Official Duty");
  const [statusMsg, setStatusMsg] = useState<string | null>(null);

  const facultyToken = (user?.full_name || "")
    .replace(/\(.*?\)/g, "")
    .replace(/^(Dr\.|Prof\.|Mr\.|Ms\.)\s*/i, "")
    .trim()
    .toLowerCase()
    .split(" ")[0] || "";

  const loadData = useCallback(async () => {
    try {
      const [ttEntries, cancelRes, notifRes] = await Promise.all([
        api.getTimetables({ department: deptCode }),
        api.getCancelledClasses({ department: deptCode }),
        api.getNotifications({ department: deptCode, role: "faculty" }),
      ]);

      const allEntries = Array.isArray(ttEntries) ? ttEntries : [];
      const matched = facultyToken
        ? allEntries.filter((e: any) => (e.faculty || "").toLowerCase().includes(facultyToken))
        : allEntries;
      setMyClasses(matched);
      setCancelledClasses(cancelRes?.cancelled_classes || []);
      setNotifications(Array.isArray(notifRes) ? notifRes : []);
    } catch {
      // ignore transient error
    } finally {
      setLoading(false);
    }
  }, [deptCode, facultyToken]);

  useEffect(() => {
    loadData();
    const timer = setInterval(loadData, 5000);
    return () => clearInterval(timer);
  }, [loadData]);

  const handleConfirmCancel = async (e: React.FormEvent) => {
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
        division: cancelTarget.division || "A",
        batch: cancelTarget.batch || null,
        department: deptCode,
        cancelled_by: user?.full_name || "Faculty Member",
        cancelled_by_email: user?.email || "",
        reason: cancelReason,
      });
      await loadData();
      setStatusMsg(
        `Cancelled ${cancelTarget.code} (Div ${cancelTarget.division}) on ${cancelDate}. Students, HOD & Admin notified; slot is open for booking.`
      );
      setTimeout(() => setStatusMsg(null), 6000);
    } catch (err: any) {
      alert(err?.response?.data?.detail || "Failed to cancel class.");
    } finally {
      setCancelTarget(null);
    }
  };

  const handleRestore = async (cancelledId: string) => {
    try {
      await api.restoreScheduledClass(cancelledId);
      await loadData();
      setStatusMsg("Class restored to active timetable.");
      setTimeout(() => setStatusMsg(null), 4000);
    } catch (err: any) {
      alert(err?.response?.data?.detail || "Cannot restore class.");
    }
  };

  const totalWeeklyHours = myClasses.reduce((sum, c) => sum + (Number(c.duration) || 1), 0);
  const uniqueRooms = Array.from(new Set(myClasses.map((c) => c.room).filter(Boolean)));
  const uniqueSubjects = Array.from(new Set(myClasses.map((c) => `${c.code} - ${c.subject}`)));

  return (
    <div className="space-y-6">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 bg-white p-6 rounded-xl border shadow-sm">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">
            Faculty Dashboard — {user?.full_name || "Lecturer"}
          </h1>
          <p className="text-slate-600 text-sm">
            Department of {deptCode} • View or cancel any of your regular classes, and track live notifications.
          </p>
        </div>
        <Link
          to="/booking"
          className="px-4 py-2 bg-red-800 hover:bg-red-900 text-white rounded-lg text-sm font-medium transition shadow-sm"
        >
          Open Class &amp; Lab Booking
        </Link>
      </div>

      {statusMsg && (
        <div className="flex items-center gap-2 p-4 bg-emerald-50 border border-emerald-200 text-emerald-900 rounded-lg text-sm">
          <CheckCircle2 className="h-5 w-5 text-emerald-600 shrink-0" />
          <span>{statusMsg}</span>
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Card className="bg-white border">
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-bold text-slate-700 flex items-center gap-2">
              <BookOpen className="h-4 w-4 text-red-700" /> My Courses ({uniqueSubjects.length})
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-2 max-h-36 overflow-y-auto">
              {uniqueSubjects.length === 0 ? (
                <p className="text-xs text-slate-500">No assigned courses found.</p>
              ) : (
                uniqueSubjects.map((sub, i) => (
                  <div key={i} className="flex justify-between items-center p-2 bg-slate-50 rounded text-xs">
                    <span className="font-medium text-slate-800 truncate">{sub}</span>
                  </div>
                ))
              )}
            </div>
          </CardContent>
        </Card>

        <Card className="bg-white border">
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-bold text-slate-700 flex items-center gap-2">
              <Clock className="h-4 w-4 text-blue-600" /> Weekly Teaching Load
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold text-slate-900">{totalWeeklyHours} hrs</div>
            <p className="text-xs text-slate-500 mt-1">
              {myClasses.length} scheduled sessions across {deptCode}
            </p>
          </CardContent>
        </Card>

        <Card className="bg-white border">
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-bold text-slate-700 flex items-center gap-2">
              <MapPin className="h-4 w-4 text-emerald-600" /> Assigned Rooms ({uniqueRooms.length})
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-1.5 max-h-36 overflow-y-auto">
              {uniqueRooms.length === 0 ? (
                <p className="text-xs text-slate-500">No rooms assigned.</p>
              ) : (
                uniqueRooms.map((r, i) => (
                  <div key={i} className="flex justify-between items-center p-2 bg-slate-50 rounded text-xs">
                    <span className="font-medium text-slate-800">{r}</span>
                    <span className="text-slate-400">{deptCode}</span>
                  </div>
                ))
              )}
            </div>
          </CardContent>
        </Card>
      </div>

      {/* ALL Scheduled Classes for This Lecturer with Direct Cancel Action */}
      <Card className="bg-white border shadow-sm">
        <CardHeader className="border-b pb-3 flex flex-row items-center justify-between">
          <CardTitle className="text-base font-bold text-slate-900 flex items-center gap-2">
            <Calendar className="h-5 w-5 text-red-700" />
            All My Regular Scheduled Classes ({myClasses.length})
          </CardTitle>
          <Link to="/timetable" className="text-xs font-semibold text-red-700 hover:underline">
            View Full Timetable →
          </Link>
        </CardHeader>
        <CardContent className="p-0">
          {loading ? (
            <div className="p-6 text-center text-xs text-slate-500">Loading your classes from MongoDB...</div>
          ) : myClasses.length === 0 ? (
            <div className="p-6 text-center text-xs text-slate-500">No scheduled classes matched for {user?.full_name}.</div>
          ) : (
            <Table>
              <TableHeader>
                <TableRow className="bg-slate-50">
                  <TableHead className="text-xs font-semibold">Day &amp; Time</TableHead>
                  <TableHead className="text-xs font-semibold">Course</TableHead>
                  <TableHead className="text-xs font-semibold">Division &amp; Year</TableHead>
                  <TableHead className="text-xs font-semibold">Room</TableHead>
                  <TableHead className="text-xs font-semibold">Status</TableHead>
                  <TableHead className="text-xs font-semibold text-right">Action</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {myClasses.map((c, idx) => {
                  const cancelled = cancelledClasses.find((cc) => cc.entry_id === c.id);
                  return (
                    <TableRow key={c.id || idx} className="hover:bg-slate-50/50">
                      <TableCell className="text-xs">
                        <div className="font-bold text-slate-900">{c.day}</div>
                        <div className="font-mono text-[11px] text-slate-600">{c.time}</div>
                      </TableCell>
                      <TableCell className="text-xs">
                        <div className="font-bold text-slate-900">{c.code}</div>
                        <div className="text-slate-600">{c.subject}</div>
                      </TableCell>
                      <TableCell className="text-xs">
                        <span className="px-2 py-0.5 rounded bg-slate-100 border font-mono font-bold text-slate-800">
                          {c.year || "Y3"} • Div {c.division}
                        </span>
                        {c.batch && <div className="text-[10px] text-slate-500 mt-0.5">{c.batch}</div>}
                      </TableCell>
                      <TableCell className="text-xs font-medium text-slate-800">{c.room}</TableCell>
                      <TableCell>
                        {cancelled ? (
                          cancelled.rebooked_by ? (
                            <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-blue-100 text-blue-800">
                              Rebooked by {cancelled.rebooked_by}
                            </span>
                          ) : (
                            <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-bold bg-amber-100 text-amber-800 border border-amber-200">
                              <Unlock className="h-3 w-3" /> Cancelled ({cancelled.date})
                            </span>
                          )
                        ) : (
                          <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-100 text-emerald-800">
                            Scheduled
                          </span>
                        )}
                      </TableCell>
                      <TableCell className="text-right">
                        {cancelled ? (
                          !cancelled.rebooked_by ? (
                            <button
                              onClick={() => handleRestore(cancelled.id)}
                              className="inline-flex items-center gap-1 px-2.5 py-1 text-xs font-medium text-slate-700 bg-slate-100 hover:bg-slate-200 border rounded cursor-pointer"
                            >
                              <RotateCcw className="h-3 w-3" /> Restore
                            </button>
                          ) : (
                            <span className="text-[11px] text-slate-400 italic">Claimed</span>
                          )
                        ) : (
                          <button
                            onClick={() => setCancelTarget(c)}
                            className="inline-flex items-center gap-1 px-2.5 py-1 text-xs font-medium text-red-700 hover:bg-red-50 border border-red-200 rounded cursor-pointer"
                          >
                            <XCircle className="h-3.5 w-3.5" /> Cancel Class
                          </button>
                        )}
                      </TableCell>
                    </TableRow>
                  );
                })}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>

      <Card className="bg-white border">
        <CardHeader className="border-b pb-3">
          <CardTitle className="text-base font-bold text-slate-900 flex items-center gap-2">
            <Bell className="h-4 w-4 text-red-700" /> Recent Department Notifications
          </CardTitle>
        </CardHeader>
        <CardContent className="p-4">
          <div className="space-y-3">
            {notifications.length === 0 ? (
              <p className="text-sm text-slate-500">No new notifications.</p>
            ) : (
              notifications.slice(0, 6).map((n, i) => (
                <div key={n.id || i} className="flex items-start justify-between gap-3 p-3 bg-slate-50 rounded border">
                  <div>
                    <div className="flex items-center gap-2">
                      <p className="text-sm font-semibold text-slate-900">{n.title}</p>
                      {n.division && (
                        <span className="text-[10px] font-bold bg-indigo-100 text-indigo-800 px-2 py-0.5 rounded-full">
                          {n.department} • Div {n.division}
                        </span>
                      )}
                    </div>
                    <p className="text-xs text-slate-600 mt-0.5">{n.message}</p>
                  </div>
                  <span className="text-[11px] text-slate-400 shrink-0">{n.date}</span>
                </div>
              ))
            )}
          </div>
        </CardContent>
      </Card>

      {/* Cancel Regular Class Modal */}
      {cancelTarget && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4">
          <div className="bg-white rounded-xl max-w-md w-full p-6 shadow-2xl border">
            <div className="flex items-center justify-between border-b pb-3 mb-4">
              <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2">
                <CalendarX className="h-5 w-5 text-red-700" /> Cancel Regular Class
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
                {deptCode} • Div {cancelTarget.division} • {cancelTarget.day} ({cancelTarget.time}) • {cancelTarget.room}
              </div>
            </div>
            <form onSubmit={handleConfirmCancel} className="space-y-4 text-xs">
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
                  Cancel &amp; Release Slot
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
