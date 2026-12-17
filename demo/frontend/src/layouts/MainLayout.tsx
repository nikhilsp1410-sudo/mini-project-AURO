import React from "react";
import { Outlet, useNavigate, Link, useLocation } from "react-router-dom";
import { useAuth } from "@/context/AuthContext";
import { 
  LogOut, Shield, Settings, Users, BookOpen, UserCircle,
  Calendar, Bell, CheckSquare, Activity, AlertTriangle, Layers, Building 
} from "lucide-react";

interface MainLayoutProps {
  children?: React.ReactNode;
}

export default function MainLayout({ children }: MainLayoutProps) {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  const role = user?.role || "admin";

  const isActive = (path: string) => {
    return location.pathname === path;
  };

  const navClass = (path: string) => {
    return `flex items-center gap-3 px-3 py-2 text-sm font-medium rounded-md transition ${
      isActive(path)
        ? "bg-red-800 text-white font-semibold shadow-sm"
        : "text-slate-300 hover:bg-slate-800 hover:text-white"
    }`;
  };

  return (
    <div className="flex h-screen bg-gray-50">
      {/* Sidebar Navigation */}
      <aside className="w-64 bg-slate-900 text-white hidden md:flex flex-col">
        {/* University Brand */}
        <div className="p-5 border-b border-slate-800 flex items-center gap-3">
          <div className="w-8 h-8 rounded-lg bg-red-700 flex items-center justify-center font-bold text-white shadow">
            Q
          </div>
          <div>
            <div className="font-bold text-base tracking-tight leading-tight">AURO Portal</div>
            <div className="text-[10px] text-slate-400">KLE Technological University</div>
          </div>
        </div>

        {/* Role-Customized Navigation Links */}
        <nav className="mt-4 flex-1 space-y-1.5 px-3 overflow-y-auto">
          {/* ============ ADMIN LINKS ============ */}
          {role === "admin" && (
            <>
              <div className="px-3 py-1 text-[10px] font-bold uppercase tracking-wider text-slate-500">
                Campus Administration
              </div>
              <Link to="/dashboard" className={navClass("/dashboard")}>
                <Building className="h-4 w-4" /> Campus Overview
              </Link>
              <Link to="/timetable" className={navClass("/timetable")}>
                <Calendar className="h-4 w-4 text-emerald-400" /> Sem V Timetables (Div A-D)
              </Link>
              <Link to="/resources" className={navClass("/resources")}>
                <Layers className="h-4 w-4" /> All Resources (4 Depts)
              </Link>
              <Link to="/approval" className={navClass("/approval")}>
                <CheckSquare className="h-4 w-4" /> Campus Approvals
              </Link>
              <Link to="/conflicts" className={navClass("/conflicts")}>
                <AlertTriangle className="h-4 w-4" /> Conflict Engine
              </Link>
              <Link to="/simulation" className={navClass("/simulation")}>
                <Activity className="h-4 w-4" /> What-If Simulations
              </Link>
              <Link to="/audit" className={navClass("/audit")}>
                <Shield className="h-4 w-4" /> Audit Security Logs
              </Link>
              <Link to="/notifications" className={navClass("/notifications")}>
                <Bell className="h-4 w-4 text-amber-400" /> Campus Class Alerts
              </Link>
            </>
          )}

          {/* ============ HOD / COORDINATOR LINKS ============ */}
          {role === "coordinator" && (
            <>
              <div className="px-3 py-1 text-[10px] font-bold uppercase tracking-wider text-slate-500">
                Department Portal ({user?.department || "CSE"})
              </div>
              <Link to="/dashboard" className={navClass("/dashboard")}>
                <Building className="h-4 w-4" /> HOD Dashboard
              </Link>
              <Link to="/timetable" className={navClass("/timetable")}>
                <Calendar className="h-4 w-4 text-emerald-400" /> Department Timetable
              </Link>
              <Link to="/hod-approvals" className={navClass("/hod-approvals")}>
                <CheckSquare className="h-4 w-4" /> Booking Approvals
              </Link>
              <Link to="/resources" className={navClass("/resources")}>
                <Users className="h-4 w-4" /> Dept Faculty & Labs
              </Link>
              <Link to="/conflicts" className={navClass("/conflicts")}>
                <AlertTriangle className="h-4 w-4" /> Dept Conflicts
              </Link>
              <Link to="/notifications" className={navClass("/notifications")}>
                <Bell className="h-4 w-4 text-amber-400" /> Dept Class Alerts
              </Link>
            </>
          )}

          {/* ============ LECTURER / FACULTY LINKS ============ */}
          {role === "faculty" && (
            <>
              <div className="px-3 py-1 text-[10px] font-bold uppercase tracking-wider text-slate-500">
                Faculty Workspace
              </div>
              <Link to="/dashboard" className={navClass("/dashboard")}>
                <Users className="h-4 w-4" /> Faculty Portal
              </Link>
              <Link to="/booking" className={navClass("/booking")}>
                <Calendar className="h-4 w-4 text-amber-400" /> Class & Lab Booking
              </Link>
              <Link to="/timetable" className={navClass("/timetable")}>
                <Calendar className="h-4 w-4 text-emerald-400" /> Academic Timetable
              </Link>
              <Link to="/notifications" className={navClass("/notifications")}>
                <Bell className="h-4 w-4" /> Academic Alerts
              </Link>
            </>
          )}

          {/* ============ STUDENT LINKS ============ */}
          {role === "student" && (
            <>
              <div className="px-3 py-1 text-[10px] font-bold uppercase tracking-wider text-slate-500">
                Student Portal
              </div>
              <Link to="/dashboard" className={navClass("/dashboard")}>
                <BookOpen className="h-4 w-4" /> Student Portal
              </Link>
              <Link to="/timetable" className={navClass("/timetable")}>
                <Calendar className="h-4 w-4 text-emerald-400" /> My Class Timetable
              </Link>
              <Link to="/notifications" className={navClass("/notifications")}>
                <Bell className="h-4 w-4 text-amber-400" /> Class Notifications
              </Link>
            </>
          )}

          {/* ============ ACCOUNT / PROFILE (ALL USERS) ============ */}
          <div className="pt-3 mt-3 border-t border-slate-800/80">
            <div className="px-3 py-1 text-[10px] font-bold uppercase tracking-wider text-slate-500">
              Account
            </div>
            <Link to="/profile" className={navClass("/profile")}>
              <UserCircle className="h-4 w-4 text-sky-400" /> My Profile & Affiliation
            </Link>
          </div>
        </nav>

        {/* User Card & Sign Out */}
        <div className="p-4 border-t border-slate-800 bg-slate-950/40">
          <Link to="/profile" className="flex items-center justify-between mb-3 hover:opacity-90 transition">
            <div className="truncate">
              <div className="text-xs font-bold text-white truncate">{user?.full_name}</div>
              <div className="text-[11px] text-slate-400 truncate">{user?.email}</div>
            </div>
            <span className="text-[10px] uppercase font-bold px-2 py-0.5 rounded bg-red-900/60 text-red-200 border border-red-800">
              {role}
            </span>
          </Link>

          <button
            onClick={handleLogout}
            className="w-full flex items-center justify-center gap-2 px-3 py-2 text-xs font-semibold rounded-md bg-slate-800 text-red-300 hover:bg-red-950 hover:text-red-100 transition"
          >
            <LogOut className="h-3.5 w-3.5" /> Sign Out
          </button>
        </div>
      </aside>

      {/* Main Content Area */}
      <div className="flex-1 overflow-hidden flex flex-col">
        {/* Top Header */}
        <header className="h-16 border-b bg-white flex items-center justify-between px-6 shadow-sm">
          <div className="flex items-center gap-3">
            <div className="md:hidden font-bold text-red-800">AURO</div>
            <span className="text-xs bg-slate-100 text-slate-700 px-2.5 py-1 rounded-md font-semibold">
              KLE Tech • Belagavi Campus
            </span>
            {role === "coordinator" && (
              <span className="text-xs bg-blue-100 text-blue-800 px-2.5 py-0.5 rounded-full font-bold">
                {user?.department || "CSE"} Department Only
              </span>
            )}
            {role === "faculty" && (
              <span className="text-xs bg-amber-100 text-amber-800 px-2.5 py-0.5 rounded-full font-bold">
                Class Booking Active
              </span>
            )}
            {role === "student" && (
              <span className="text-xs bg-emerald-100 text-emerald-800 px-2.5 py-0.5 rounded-full font-bold">
                Student Class Alerts
              </span>
            )}
          </div>

          <div className="flex items-center gap-4">
            {/* Student / Faculty Notification Shortcut */}
            <Link
              to="/notifications"
              className="relative p-2 rounded-lg text-slate-600 hover:bg-slate-100 transition"
              title="Class & Academic Notifications"
            >
              <Bell className="h-5 w-5" />
              <span className="absolute top-1.5 right-1.5 w-2 h-2 rounded-full bg-red-600" />
            </Link>

            <div className="h-6 w-px bg-slate-200" />

            <div className="text-right hidden sm:block">
              <div className="text-xs font-bold text-slate-800">{user?.full_name}</div>
              <div className="text-[10px] text-slate-500 uppercase tracking-wider">{role}</div>
            </div>

            <button
              onClick={handleLogout}
              className="text-xs text-slate-500 hover:text-slate-800 font-medium px-2 py-1 rounded hover:bg-slate-100"
            >
              Sign out
            </button>
          </div>
        </header>

        {/* Scrollable Main Area */}
        <main className="flex-1 overflow-y-auto p-6 bg-slate-50/50">
          {children || <Outlet />}
        </main>
      </div>
    </div>
  );
}
