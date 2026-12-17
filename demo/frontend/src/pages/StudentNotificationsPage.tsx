import React, { useState, useEffect, useCallback } from "react";
import { useAuth } from "@/context/AuthContext";
import { api } from "@/services/api";
import { Card, CardTitle } from "@/components/ui/card";
import {
  Bell,
  Calendar,
  Clock,
  MapPin,
  CheckCheck,
  XCircle,
} from "lucide-react";

interface NotificationItem {
  id: string;
  type: "schedule" | "lab" | "booking" | "exam" | "announcement" | "cancellation";
  isReminder?: boolean;
  title: string;
  message: string;
  time: string;
  date: string;
  facility?: string;
  department?: string;
  division?: string;
  isRead: boolean;
}

export default function StudentNotificationsPage() {
  const { user } = useAuth();
  const userDept = user?.department || "CSE";
  const userDiv = user?.division;
  const [filter, setFilter] = useState<string>("all");
  const [items, setItems] = useState<NotificationItem[]>([]);

  const fetchLiveNotifications = useCallback(async () => {
    try {
      const params: { department?: string; division?: string; role?: string } = {
        role: user?.role,
      };
      if (user?.role === "student") {
        params.department = userDept;
        if (userDiv) params.division = userDiv;
      } else if (user?.role === "coordinator" || user?.role === "faculty") {
        params.department = userDept;
      }
      const data = await api.getNotifications(params);
      if (Array.isArray(data)) {
        setItems(data);
      }
    } catch {
      // Keep current list on transient network error
    }
  }, [user?.role, userDept, userDiv]);

  useEffect(() => {
    fetchLiveNotifications();
    const timer = setInterval(fetchLiveNotifications, 5000);
    return () => clearInterval(timer);
  }, [fetchLiveNotifications]);

  const unreadCount = items.filter((n) => !n.isRead).length;

  const markAllRead = async () => {
    setItems((prev) => prev.map((n) => ({ ...n, isRead: true })));
    try {
      await api.markAllNotificationsRead({
        role: user?.role,
        department: user?.role === "admin" ? undefined : userDept,
        division: user?.role === "student" ? userDiv : undefined,
      });
    } catch {
      // ignore
    }
  };

  const toggleRead = async (id: string) => {
    const target = items.find((n) => n.id === id);
    const nextState = !target?.isRead;
    setItems((prev) => prev.map((n) => (n.id === id ? { ...n, isRead: nextState } : n)));
    try {
      await api.markNotificationRead(id, nextState);
    } catch {
      // ignore
    }
  };

  const filteredItems = items.filter((n) => {
    if (filter === "all") return true;
    if (filter === "unread") return !n.isRead;
    return n.type === filter;
  });

  return (
    <div className="space-y-6">
      {/* Student Banner */}
      <div className="bg-white p-6 rounded-xl border shadow-sm flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <span className="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-emerald-100 text-emerald-800">
              Live Notification Center
            </span>
            <span className="text-xs text-slate-500">• Real-Time MongoDB Feed</span>
          </div>
          <h1 className="text-2xl font-bold text-slate-900 mt-1">Class Schedules & Academic Alerts</h1>
          <p className="text-slate-600 text-sm">
            Real-time feed of scheduled classes, cancellations, lab sessions, and division-specific updates.
          </p>
        </div>

        <div className="flex items-center gap-3">
          <div className="p-3 bg-slate-50 rounded-lg border text-right">
            <div className="text-xs text-slate-500">Active Scope</div>
            <div className="text-sm font-bold text-slate-900">
              {userDept} {userDiv ? `• Div ${userDiv}` : "• All Divisions"}
            </div>
          </div>
          {unreadCount > 0 && (
            <button
              onClick={markAllRead}
              className="flex items-center gap-1.5 px-3 py-2 bg-slate-800 text-white rounded-lg text-xs font-medium hover:bg-slate-900 transition cursor-pointer"
            >
              <CheckCheck className="h-3.5 w-3.5" /> Mark All Read
            </button>
          )}
        </div>
      </div>

      {/* Filter Tabs */}
      <div className="flex flex-wrap gap-2">
        <button
          onClick={() => setFilter("all")}
          className={`px-3 py-1.5 rounded-lg text-xs font-medium transition cursor-pointer ${
            filter === "all" ? "bg-slate-900 text-white" : "bg-white border text-slate-600 hover:bg-slate-50"
          }`}
        >
          All Notifications ({items.length})
        </button>
        <button
          onClick={() => setFilter("unread")}
          className={`px-3 py-1.5 rounded-lg text-xs font-medium transition flex items-center gap-1 cursor-pointer ${
            filter === "unread" ? "bg-red-700 text-white" : "bg-white border text-slate-600 hover:bg-slate-50"
          }`}
        >
          Unread Alerts
          {unreadCount > 0 && (
            <span className="bg-red-200 text-red-900 text-[10px] px-1.5 py-0.2 rounded-full font-bold">
              {unreadCount}
            </span>
          )}
        </button>
        <button
          onClick={() => setFilter("booking")}
          className={`px-3 py-1.5 rounded-lg text-xs font-medium transition cursor-pointer ${
            filter === "booking" ? "bg-slate-900 text-white" : "bg-white border text-slate-600 hover:bg-slate-50"
          }`}
        >
          Scheduled / Extra Classes
        </button>
        <button
          onClick={() => setFilter("cancellation")}
          className={`px-3 py-1.5 rounded-lg text-xs font-medium transition cursor-pointer ${
            filter === "cancellation" ? "bg-slate-900 text-white" : "bg-white border text-slate-600 hover:bg-slate-50"
          }`}
        >
          Cancelled Classes
        </button>
        <button
          onClick={() => setFilter("lab")}
          className={`px-3 py-1.5 rounded-lg text-xs font-medium transition cursor-pointer ${
            filter === "lab" ? "bg-slate-900 text-white" : "bg-white border text-slate-600 hover:bg-slate-50"
          }`}
        >
          Lab Practical Sessions
        </button>
        <button
          onClick={() => setFilter("announcement")}
          className={`px-3 py-1.5 rounded-lg text-xs font-medium transition cursor-pointer ${
            filter === "announcement" ? "bg-slate-900 text-white" : "bg-white border text-slate-600 hover:bg-slate-50"
          }`}
        >
          Announcements
        </button>
      </div>

      {/* Notifications Feed */}
      <div className="space-y-3">
        {filteredItems.length === 0 ? (
          <Card className="p-8 text-center text-slate-500 bg-white">
            <Bell className="h-8 w-8 mx-auto text-slate-300 mb-2" />
            <p className="text-sm">No notifications found in this category.</p>
          </Card>
        ) : (
          filteredItems.map((n) => (
            <Card
              key={n.id}
              className={`p-4 border transition hover:shadow-sm bg-white ${
                !n.isRead ? "border-l-4 border-l-red-700 bg-red-50/20" : ""
              }`}
            >
              <div className="flex items-start justify-between gap-4">
                <div className="flex items-start gap-3">
                  <div
                    className={`w-9 h-9 rounded-lg flex items-center justify-center shrink-0 mt-0.5 ${
                      n.type === "cancellation"
                        ? "bg-red-100 text-red-700"
                        : n.type === "booking"
                        ? "bg-blue-100 text-blue-700"
                        : n.type === "lab"
                        ? "bg-amber-100 text-amber-700"
                        : n.type === "exam"
                        ? "bg-purple-100 text-purple-700"
                        : "bg-emerald-100 text-emerald-700"
                    }`}
                  >
                    {n.type === "cancellation" ? (
                      <XCircle className="h-4 w-4" />
                    ) : n.type === "booking" ? (
                      <Calendar className="h-4 w-4" />
                    ) : n.type === "lab" ? (
                      <Clock className="h-4 w-4" />
                    ) : (
                      <Bell className="h-4 w-4" />
                    )}
                  </div>

                  <div>
                    <div className="flex items-center gap-2 flex-wrap">
                      <h3 className="text-sm font-bold text-slate-900">{n.title}</h3>
                      {!n.isRead && (
                        <span className="bg-red-700 text-white text-[9px] font-bold px-1.5 py-0.2 rounded uppercase tracking-wider">
                          New
                        </span>
                      )}
                      {n.isReminder && (
                        <span className="bg-amber-100 text-amber-900 border border-amber-300 text-[10px] font-bold px-2 py-0.5 rounded-full">
                          Today&apos;s Reminder
                        </span>
                      )}
                      {(n.department || n.division) && (
                        <span className="text-[11px] font-bold bg-indigo-100 text-indigo-800 border border-indigo-200 px-2 py-0.5 rounded-full">
                          {n.department || "CSE"} • {n.division ? `Div ${n.division}` : "All Divs"}
                        </span>
                      )}
                      <span className="text-xs bg-slate-100 text-slate-600 px-2 py-0.5 rounded capitalize">
                        {n.type}
                      </span>
                    </div>

                    <p className="text-xs text-slate-600 mt-1 leading-relaxed">{n.message}</p>

                    <div className="flex items-center gap-4 mt-2 text-xs text-slate-500 flex-wrap">
                      <span className="flex items-center gap-1 font-medium text-slate-700">
                        <Calendar className="h-3.5 w-3.5 text-slate-400" /> {n.date}
                      </span>
                      <span className="flex items-center gap-1">
                        <Clock className="h-3.5 w-3.5 text-slate-400" /> {n.time}
                      </span>
                      {n.facility && (
                        <span className="flex items-center gap-1 text-red-700 font-medium">
                          <MapPin className="h-3.5 w-3.5" /> {n.facility}
                        </span>
                      )}
                    </div>
                  </div>
                </div>

                <button
                  onClick={() => toggleRead(n.id)}
                  className="text-xs text-slate-400 hover:text-slate-700 shrink-0 cursor-pointer"
                >
                  {n.isRead ? "Mark unread" : "Mark read"}
                </button>
              </div>
            </Card>
          ))
        )}
      </div>
    </div>
  );
}
