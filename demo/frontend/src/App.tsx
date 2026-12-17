import { createBrowserRouter, RouterProvider, Navigate } from "react-router-dom";
import LoginPage from "@/pages/LoginPage";
import MainLayout from "@/layouts/MainLayout";
import DashboardPage from "@/pages/DashboardPage";
import ResourceManagementPage from "@/pages/ResourceManagementPage";
import TimetableManagementPage from "@/pages/TimetableManagementPage";
import FacultyBookingPage from "@/pages/FacultyBookingPage";
import StudentNotificationsPage from "@/pages/StudentNotificationsPage";
import ConflictCenterPage from "@/pages/ConflictCenterPage";
import SimulationCenterPage from "@/pages/SimulationCenterPage";
import AlternativeComparisonPage from "@/pages/AlternativeComparisonPage";
import ApprovalCenterPage from "@/pages/ApprovalCenterPage";
import AuditLogsPage from "@/pages/AuditLogsPage";
import ProfilePage from "@/pages/ProfilePage";
import NotFoundPage from "@/pages/NotFoundPage";
import { AuthProvider, useAuth } from "@/context/AuthContext";

function RootRoute() {
  const { isAuthenticated, isLoading } = useAuth();

  if (isLoading) {
    return (
      <div className="flex h-screen items-center justify-center bg-slate-50">
        <div className="text-center">
          <div className="inline-block h-8 w-8 animate-spin rounded-full border-4 border-solid border-red-700 border-r-transparent" />
          <p className="mt-3 text-sm font-semibold text-slate-700">Loading AURO...</p>
        </div>
      </div>
    );
  }

  return isAuthenticated ? <Navigate to="/dashboard" replace /> : <LoginPage />;
}

const router = createBrowserRouter([
  {
    path: "/",
    element: <RootRoute />,
  },
  {
    path: "/login",
    element: <LoginPage />,
  },
  {
    element: <MainLayout />,
    children: [
      { path: "/dashboard", element: <DashboardPage /> },
      { path: "/timetable", element: <TimetableManagementPage /> },
      { path: "/resources", element: <ResourceManagementPage /> },
      { path: "/booking", element: <FacultyBookingPage /> },
      { path: "/notifications", element: <StudentNotificationsPage /> },
      { path: "/hod-approvals", element: <ApprovalCenterPage /> },
      { path: "/conflicts", element: <ConflictCenterPage /> },
      { path: "/simulation", element: <SimulationCenterPage /> },
      { path: "/alternatives", element: <AlternativeComparisonPage /> },
      { path: "/approval", element: <ApprovalCenterPage /> },
      { path: "/audit", element: <AuditLogsPage /> },
      { path: "/profile", element: <ProfilePage /> },
    ],
  },
  {
    path: "*",
    element: <NotFoundPage />,
  },
]);

export default function App() {
  return (
    <AuthProvider>
      <RouterProvider router={router} />
    </AuthProvider>
  );
}
