import React, { useState, useEffect, useCallback } from "react";
import { useAuth } from "@/context/AuthContext";
import { api } from "@/services/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import {
  Bell,
  Calendar,
  MapPin,
  CheckCircle2,
  XCircle,
} from "lucide-react";
import { KLE_TIMETABLE_ENTRIES } from "@/data/timetableData";

interface StudentNotification {
  id: string;
  isReminder?: boolean;
  title: string;
  message: string;
  type: string;
  date: string;
  time: string;
  facility?: string;
  department?: string;
  division?: string;
  isRead: boolean;
}

export default function StudentDashboardPage() {
  const { user } = useAuth();
  const userDept = user?.department || "CSE";
  const userDiv = user?.division || "A";
  const todayISO = new Date().toISOString().split("T")[0];
  const dayNames = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];
  const todayDay = dayNames[new Date().getDay()];

  const [notifications, setNotifications] = useState<StudentNotification[]>([]);
  const [todayTimetable, setTodayTimetable] = useState<any[]>([]);
  const [cancelledToday, setCancelledToday] = useState<any[]>([]);
  const [extraBookingsToday, setExtraBookingsToday] = useState<any[]>([]);
  const [filterCategory, setFilterCategory] = useState<string>("ALL");

  const fetchLiveData = useCallback(async () => {
    try {
      const [notifRes, ttRes, cancelRes, bookRes] = await Promise.all([
        api.getNotifications({ department: userDept, division: userDiv, role: "student" }),
        api.getTimetables({ department: userDept, year: "Y3", division: userDiv }),
        api.getCancelledClasses({ department: userDept }),
        api.getBookings({ department: userDept, limit: 200 }),
      ]);

      if (Array.isArray(notifRes)) {
        setNotifications(notifRes);
      }

      const ttList = Array.isArray(ttRes) && ttRes.length > 0
        ? ttRes
        : KLE_TIMETABLE_ENTRIES.filter((e) => e.division === userDiv);
      setTodayTimetable(ttList.filter((e: any) => e.day === todayDay));

      const cancels = (cancelRes?.cancelled_classes || []).filter(
        (c: any) => c.date === todayISO
      );
      setCancelledToday(cancels);

      const extras = (bookRes?.bookings || []).filter(
        (b: any) =>
          b.date === todayISO &&
          b.status === "Auto-Approved" &&
          (b.division || "A").toUpperCase() === userDiv.toUpperCase()
      );
      setExtraBookingsToday(extras);
    } catch {
      // ignore transient error
    }
  }, [userDept, userDiv, todayISO, todayDay]);

  useEffect(() => {
    fetchLiveData();
    const timer = setInterval(fetchLiveData, 5000);
    return () => clearInterval(timer);
  }, [fetchLiveData]);

  const markAllRead = async () => {
    setNotifications((prev) => prev.map((n) => ({ ...n, isRead: true })));
    try {
      await api.markAllNotificationsRead({ department: userDept, division: userDiv, role: "student" });
    } catch {
      // ignore
    }
  };

  const filteredNotifications =
    filterCategory === "ALL"
      ? notifications
      : notifications.filter((n) => n.type === filterCategory);

  return (
    <div className="space-y-6">
      {/* Student Banner */}
      <div className="bg-white p-6 rounded-xl border shadow-sm flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <span className="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-emerald-100 text-emerald-800">
              Student Portal
            </span>
            <span className="text-xs text-slate-500">• B.E. {userDept} • Live Daily Schedule</span>
          </div>
          <h1 className="text-2xl font-bold text-slate-900 mt-1">
            Welcome, {user?.full_name || "Student"}
          </h1>
          <p className="text-slate-600 text-sm mt-0.5">
            Department: <span className="font-semibold text-slate-900">{userDept}</span> • Division{" "}
            <span className="font-bold text-red-700">{userDiv}</span> • Today: {todayDay}, {todayISO}
          </p>
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={markAllRead}
            className="flex items-center gap-1.5 px-3 py-2 text-xs font-medium border rounded-lg bg-white hover:bg-slate-50 text-slate-700 shadow-sm cursor-pointer"
          >
            <CheckCircle2 className="h-3.5 w-3.5 text-emerald-600" />
            Mark all read
          </button>
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card className="p-4 border bg-white">
          <span className="text-xs font-medium text-slate-500 uppercase">My Cohort</span>
          <div className="text-2xl font-bold text-slate-900 mt-1">
            {userDept} - Div {userDiv}
          </div>
          <span className="text-xs text-slate-500 mt-1">
            Home Hall: {userDiv === "D" ? "AI Room" : "Step Hall"}
          </span>
        </Card>
        <Card className="p-4 border bg-white">
          <span className="text-xs font-medium text-slate-500 uppercase">Today's Sessions ({todayDay})</span>
          <div className="text-2xl font-bold text-slate-900 mt-1">
            {todayTimetable.length + extraBookingsToday.length} Classes
          </div>
          <span className="text-xs text-emerald-600 font-semibold mt-1">
            {cancelledToday.length > 0 ? `${cancelledToday.length} cancelled today` : "Live MongoDB Sync"}
          </span>
        </Card>
        <Card className="p-4 border bg-white">
          <span className="text-xs font-medium text-slate-500 uppercase">Unread Notifications</span>
          <div className="text-2xl font-bold text-red-800 mt-1">
            {notifications.filter((n) => !n.isRead).length}
          </div>
          <span className="text-xs text-red-600 mt-1">Live MongoDB Sync</span>
        </Card>
        <Card className="p-4 border bg-white">
          <span className="text-xs font-medium text-slate-500 uppercase">Total Alerts</span>
          <div className="text-2xl font-bold text-slate-900 mt-1">{notifications.length}</div>
          <span className="text-xs text-blue-600 mt-1">For Div {userDiv}</span>
        </Card>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Column: Real-Time Notifications */}
        <div className="lg:col-span-2 space-y-4">
          <Card className="border shadow-sm bg-white">
            <CardHeader className="border-b pb-3 flex flex-row items-center justify-between flex-wrap gap-2">
              <div>
                <CardTitle className="text-base font-bold text-slate-900 flex items-center gap-2">
                  <Bell className="h-5 w-5 text-red-700" />
                  Live Class & Schedule Notifications
                </CardTitle>
                <p className="text-xs text-slate-500 mt-0.5">
                  Real-time alerts showing division, venue, and schedule changes.
                </p>
              </div>

              <div className="flex gap-1 text-xs">
                {[
                  { id: "ALL", label: "All" },
                  { id: "booking", label: "Scheduled" },
                  { id: "cancellation", label: "Cancelled" },
                  { id: "lab", label: "Labs" },
                ].map((cat) => (
                  <button
                    key={cat.id}
                    onClick={() => setFilterCategory(cat.id)}
                    className={`px-2.5 py-1 rounded-full text-[11px] font-semibold transition cursor-pointer ${
                      filterCategory === cat.id
                        ? "bg-slate-900 text-white"
                        : "bg-slate-100 text-slate-600 hover:bg-slate-200"
                    }`}
                  >
                    {cat.label}
                  </button>
                ))}
              </div>
            </CardHeader>
            <CardContent className="p-4 space-y-3">
              {filteredNotifications.length === 0 ? (
                <p className="text-xs text-slate-500 py-4 text-center">No notifications in this category.</p>
              ) : (
                filteredNotifications.map((n) => (
                  <div
                    key={n.id}
                    className={`p-3.5 rounded-xl border transition ${
                      !n.isRead ? "bg-red-50/40 border-red-200" : "bg-white border-slate-200 hover:bg-slate-50/60"
                    }`}
                  >
                    <div className="flex items-start justify-between gap-2">
                      <div className="flex items-center gap-2 flex-wrap">
                        <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-indigo-100 text-indigo-800 border border-indigo-200">
                          {n.department || userDept} • {n.division ? `Div ${n.division}` : "All Divs"}
                        </span>
                        {n.isReminder && (
                          <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-amber-100 text-amber-900 border border-amber-300">
                            Today&apos;s Reminder
                          </span>
                        )}
                        <span
                          className={`px-2 py-0.5 rounded text-[10px] font-bold capitalize ${
                            n.type === "cancellation"
                              ? "bg-red-100 text-red-800"
                              : n.type === "lab"
                              ? "bg-amber-100 text-amber-800"
                              : "bg-blue-100 text-blue-800"
                          }`}
                        >
                          {n.type}
                        </span>
                        {!n.isRead && <span className="w-2 h-2 rounded-full bg-red-600 animate-pulse" />}
                      </div>
                      <span className="text-[11px] text-slate-400 font-medium">{n.date}</span>
                    </div>

                    <h3 className="text-sm font-bold text-slate-900 mt-1.5">{n.title}</h3>
                    <p className="text-xs text-slate-600 mt-1 leading-relaxed">{n.message}</p>
                    <div className="flex items-center gap-3 text-[11px] text-slate-500 mt-2">
                      <span>{n.time}</span>
                      {n.facility && (
                        <span className="text-red-700 font-semibold flex items-center gap-1">
                          <MapPin className="h-3 w-3" /> {n.facility}
                        </span>
                      )}
                    </div>
                  </div>
                ))
              )}
            </CardContent>
          </Card>
        </div>

        {/* Right Column: Today's Live Schedule */}
        <div className="space-y-4">
          <Card className="border shadow-sm bg-white">
            <CardHeader className="border-b pb-3">
              <CardTitle className="text-base font-bold text-slate-900 flex items-center gap-2">
                <Calendar className="h-5 w-5 text-red-700" />
                {todayDay} Live Schedule ({todayISO})
              </CardTitle>
              <p className="text-xs text-slate-500">Live Timetable • {userDept} Div {userDiv}</p>
            </CardHeader>
            <CardContent className="p-4 space-y-3">
              {todayTimetable.length === 0 && extraBookingsToday.length === 0 ? (
                <p className="text-xs text-slate-500 text-center py-4">
                  No regular or extra classes scheduled for {todayDay} ({todayISO}).
                </p>
              ) : (
                <>
                  {extraBookingsToday.map((b, i) => (
                    <div key={`bk-${i}`} className="p-3 border rounded-xl bg-indigo-50/70 border-indigo-200">
                      <div className="flex items-center justify-between text-xs">
                        <span className="font-mono font-bold text-indigo-800">{b.time_slot}</span>
                        <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-indigo-200 text-indigo-900">
                          BOOKED ({b.priority})
                        </span>
                      </div>
                      <div className="font-bold text-sm text-slate-900 mt-1">{b.course}</div>
                      <div className="text-xs text-slate-700 truncate">{b.purpose}</div>
                      <div className="flex items-center justify-between text-[11px] text-slate-500 mt-2 pt-2 border-t border-indigo-200">
                        <span className="flex items-center gap-1 font-medium text-slate-700">
                          <MapPin className="h-3 w-3 text-indigo-700" /> {b.facility}
                        </span>
                        <span className="truncate max-w-[120px]">{b.faculty_name}</span>
                      </div>
                    </div>
                  ))}
                  {todayTimetable.map((c, i) => {
                    const isCancelled = cancelledToday.find((cc) => cc.entry_id === c.id);
                    return (
                      <div
                        key={c.id || i}
                        className={`p-3 border rounded-xl transition ${
                          isCancelled
                            ? "bg-red-50/60 border-red-200"
                            : "bg-slate-50/70 hover:bg-slate-100/70"
                        }`}
                      >
                        <div className="flex items-center justify-between text-xs">
                          <span className="font-mono font-bold text-red-800">{c.time}</span>
                          {isCancelled ? (
                            <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-red-100 text-red-800 flex items-center gap-1">
                              <XCircle className="h-3 w-3" /> CANCELLED
                            </span>
                          ) : (
                            <span
                              className={`px-2 py-0.5 rounded text-[10px] font-semibold ${
                                c.type?.toLowerCase().includes("lab")
                                  ? "bg-amber-100 text-amber-800"
                                  : "bg-blue-100 text-blue-800"
                              }`}
                            >
                              {c.type}
                            </span>
                          )}
                        </div>
                        <div className={`font-bold text-sm text-slate-900 mt-1 ${isCancelled ? "line-through text-slate-500" : ""}`}>
                          {c.code}
                        </div>
                        <div className="text-xs text-slate-700 truncate">
                          {isCancelled ? `Cancelled: ${isCancelled.reason}` : c.subject}
                        </div>
                        <div className="flex items-center justify-between text-[11px] text-slate-500 mt-2 pt-2 border-t border-slate-200">
                          <span className="flex items-center gap-1 font-medium text-slate-700">
                            <MapPin className="h-3 w-3 text-red-700" /> {c.room}
                          </span>
                          <span className="truncate max-w-[120px]">{c.faculty}</span>
                        </div>
                      </div>
                    );
                  })}
                </>
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
