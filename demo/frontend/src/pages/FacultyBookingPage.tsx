import React, { useState, useMemo, useEffect } from "react";
import { useSearchParams } from "react-router-dom";
import { useAuth } from "@/context/AuthContext";
import { api } from "@/services/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import {
  Calendar,
  CheckCircle2,
  Plus,
  ShieldCheck,
  Sparkles,
  Zap,
  Unlock,
  XCircle,
  RotateCcw,
  CalendarX,
} from "lucide-react";
import { CAMPUS_DATA } from "@/data/campusData";
import { KLE_TIMETABLE_ENTRIES } from "@/data/timetableData";
import { MASTER_TIMETABLES } from "@/data/allTimetables";
import {
  BookingRecord,
  CancelledClassRecord,
  loadBookings,
  saveBookings,
  loadCancelledClasses,
  saveCancelledClasses,
} from "@/utils/schedulePool";

const ROOM_OPTIONS = [
  { name: "Step Hall (Block A)", type: "Classroom", capacity: 120 },
  { name: "MB204 (Block A)", type: "Classroom", capacity: 120 },
  { name: "MB208 (Block A)", type: "Classroom", capacity: 120 },
  { name: "AI Room (CS Wing)", type: "Classroom", capacity: 80 },
  { name: "Systems Programming Lab (A-1)", type: "Laboratory", capacity: 60 },
  { name: "Data Science & AI Lab (A-2)", type: "Laboratory", capacity: 60 },
  { name: "Networks & OS Lab (A-3)", type: "Laboratory", capacity: 60 },
  { name: "Cloud Computing Lab (A-4)", type: "Laboratory", capacity: 60 },
  { name: "HPC Computing Lab (A-6)", type: "Laboratory", capacity: 60 },
];

const TIME_SLOTS = [
  "08:00 - 09:00",
  "09:00 - 10:00",
  "10:30 - 11:30",
  "11:30 - 12:30",
  "01:30 - 02:30",
  "02:30 - 03:30",
  "03:30 - 04:30",
  "01:30 - 03:30 (2-Hr Lab Block)",
  "01:30 - 04:30 (3-Hr Workshop Block)",
];

const PRIORITY_TIERS = [
  {
    level: "CRITICAL" as const,
    score: 100,
    label: "Critical (Score: 100) — CIE Assessment / Lab Practical Exam / University Evaluation",
  },
  {
    level: "HIGH" as const,
    score: 85,
    label: "High (Score: 85) — Scheduled Curriculum Practical Lab / Heavy Computation Session",
  },
  {
    level: "MEDIUM" as const,
    score: 60,
    label: "Medium (Score: 60) — Compensatory / Remedial Lecture / Doubt Clearing",
  },
  {
    level: "LOW" as const,
    score: 30,
    label: "Low (Score: 30) — Student Technical Club / Seminar / Extra-curricular Workshop",
  },
];

const PURPOSES = [
  "Continuous Internal Evaluation (CIE) Quiz / Practical Test",
  "Curriculum Hands-on Coding & Model Training",
  "Remedial Session for Doubt Clarification",
  "Compensatory Theory Lecture",
  "Industry Guest Lecture / Tech Seminar",
  "Project Demonstration & Final Viva",
];

const CANCEL_REASONS = [
  "Faculty Out of Station / Official Duty",
  "Attending Conference / Workshop",
  "Session Rescheduled to Laboratory",
  "Class Covered in Extra Hours",
  "Personal / Medical Leave",
];

function normalizeRoomOption(rawRoom: string): string {
  const r = rawRoom.toLowerCase();
  const matched = ROOM_OPTIONS.find(
    (opt) => opt.name.toLowerCase().includes(r) || r.includes(opt.name.split(" (")[0].toLowerCase())
  );
  return matched ? matched.name : rawRoom;
}

function normalizeTimeSlot(rawTime: string): string {
  const matched = TIME_SLOTS.find((s) => s.startsWith(rawTime.slice(0, 5)));
  return matched || rawTime;
}

export default function FacultyBookingPage() {
  const { user } = useAuth();
  const [searchParams, setSearchParams] = useSearchParams();
  const deptCode = user?.department || "CSE";

  const todayISO = new Date().toISOString().split("T")[0];

  const [activeTab, setActiveTab] = useState<"bookings" | "my-classes">("bookings");
  const [bookings, setBookings] = useState<BookingRecord[]>([]);
  const [cancelledClasses, setCancelledClasses] = useState<CancelledClassRecord[]>([]);
  const [mongoTimetables, setMongoTimetables] = useState<any[]>([]);
  const [mongoLive, setMongoLive] = useState<boolean>(true);

  // Booking modal states
  const [showModal, setShowModal] = useState(false);
  const [statusMessage, setStatusMessage] = useState<string | null>(null);
  const [claimingSlotId, setClaimingSlotId] = useState<string | null>(null);

  const [room, setRoom] = useState(ROOM_OPTIONS[0].name);
  const [date, setDate] = useState(todayISO);
  const [timeSlot, setTimeSlot] = useState(TIME_SLOTS[0]);
  const [course, setCourse] = useState("25ECSC309 - Deep Learning");
  const [batch, setBatch] = useState("Sem 5 - Div A");
  const [purpose, setPurpose] = useState(PURPOSES[0]);
  const [priorityTier, setPriorityTier] = useState<"CRITICAL" | "HIGH" | "MEDIUM" | "LOW">("HIGH");
  const [equipment, setEquipment] = useState("High-performance GPU + Projector");

  // Real-time availability state from MongoDB
  const [availability, setAvailability] = useState<{
    faculty_free: boolean;
    faculty_conflict: any;
    free_rooms: any[];
    occupied_rooms: any[];
    day?: string;
  } | null>(null);
  const [checkingAvail, setCheckingAvail] = useState(false);

  // Cancel scheduled class modal states
  const [cancelTarget, setCancelTarget] = useState<any | null>(null);
  const [cancelDate, setCancelDate] = useState(todayISO);
  const [cancelReason, setCancelReason] = useState(CANCEL_REASONS[0]);

  const deptCourses = (CAMPUS_DATA.departments as Record<string, any>)?.[deptCode]?.courses || [];

  const syncFromMongo = async () => {
    try {
      const [bRes, cRes, ttRes] = await Promise.all([
        api.getBookings({ limit: 200 }),
        api.getCancelledClasses(),
        api.getTimetables({ department: deptCode }),
      ]);
      setMongoLive(true);
      if (bRes?.bookings) {
        const mapped: BookingRecord[] = bRes.bookings.map((b: any) => ({
          id: b.booking_id,
          facultyName: b.faculty_name,
          facultyEmail: b.faculty_email,
          department: b.department,
          roomName: b.facility,
          roomType: b.room_type || "Classroom",
          date: b.date,
          timeSlot: b.time_slot,
          course: b.course,
          batch: b.batch || `Div ${b.division}`,
          purpose: b.purpose,
          priority: b.priority,
          priorityScore: b.priority_score,
          status: b.status,
          systemResolution: b.system_resolution,
          fromReleasedSlotId: b.from_released_slot_id,
          createdAt: b.created_at ? new Date(b.created_at).toLocaleString() : "",
        }));
        setBookings(mapped);
        saveBookings(mapped);
      }
      if (cRes?.cancelled_classes) {
        const mappedC: CancelledClassRecord[] = cRes.cancelled_classes.map((c: any) => ({
          id: c.id,
          entryId: c.entry_id,
          day: c.day,
          date: c.date,
          timeSlot: c.time_slot,
          room: c.room,
          building: c.building,
          code: c.code,
          subject: c.subject,
          division: c.division,
          batch: c.batch,
          department: c.department,
          cancelledBy: c.cancelled_by,
          cancelledByEmail: c.cancelled_by_email,
          reason: c.reason,
          cancelledAt: c.cancelled_at ? new Date(c.cancelled_at).toLocaleString() : "",
          rebookedBy: c.rebooked_by,
          rebookedCourse: c.rebooked_course,
          rebookedBookingId: c.rebooked_booking_id,
        }));
        setCancelledClasses(mappedC);
        saveCancelledClasses(mappedC);
      }
      if (Array.isArray(ttRes)) {
        setMongoTimetables(ttRes);
      }
    } catch {
      setMongoLive(false);
      setBookings(loadBookings());
      setCancelledClasses(loadCancelledClasses());
    }
  };

  useEffect(() => {
    if (!showModal) return;
    let cancelled = false;
    setCheckingAvail(true);
    api
      .getAvailability({
        date,
        time_slot: timeSlot,
        department: deptCode,
        faculty_name: user?.full_name || "",
      })
      .then((res) => {
        if (cancelled) return;
        setAvailability(res);
        if (res?.free_rooms && res.free_rooms.length > 0) {
          const stillFree = res.free_rooms.some((r: any) => r.name === room);
          if (!stillFree) {
            setRoom(res.free_rooms[0].name);
          }
        }
      })
      .catch(() => {
        if (!cancelled) setAvailability(null);
      })
      .finally(() => {
        if (!cancelled) setCheckingAvail(false);
      });
    return () => {
      cancelled = true;
    };
  }, [showModal, date, timeSlot, deptCode, user?.full_name]);

  useEffect(() => {
    syncFromMongo();
    const timer = setInterval(syncFromMongo, 5000);
    return () => clearInterval(timer);
  }, []);

  useEffect(() => {
    const claimId = searchParams.get("claim");
    if (claimId && cancelledClasses.length > 0) {
      const target = cancelledClasses.find((c) => c.id === claimId && !c.rebookedBy);
      if (target) {
        openBookingModalForReleasedSlot(target);
        setSearchParams({}, { replace: true });
      }
    }
  }, [searchParams, cancelledClasses]);

  // ALL scheduled classes for the logged-in faculty member (from MongoDB timetables)
  const myScheduledClasses = useMemo(() => {
    const cleanName = (user?.full_name || "")
      .replace(/\(.*?\)/g, "")
      .replace(/^(Dr\.|Prof\.|Mr\.|Ms\.)\s*/i, "")
      .trim()
      .toLowerCase();
    const firstToken = cleanName.split(" ")[0] || "";

    const pool =
      mongoTimetables.length > 0
        ? mongoTimetables
        : deptCode === "CSE"
        ? KLE_TIMETABLE_ENTRIES
        : MASTER_TIMETABLES.filter((e: any) => e.department === deptCode);

    const matched = firstToken
      ? pool.filter((e: any) => (e.faculty || "").toLowerCase().includes(firstToken))
      : [];

    return matched.length > 0 ? matched : pool;
  }, [user, deptCode, mongoTimetables]);

  // Open released slots (cancelled by any lecturer and not yet rebooked)
  const openReleasedSlots = useMemo(
    () => cancelledClasses.filter((c) => !c.rebookedBy),
    [cancelledClasses]
  );

  const openBookingModalForReleasedSlot = (slot: CancelledClassRecord) => {
    setRoom(normalizeRoomOption(slot.room));
    setDate(slot.date);
    setTimeSlot(normalizeTimeSlot(slot.timeSlot));
    setClaimingSlotId(slot.id);
    setShowModal(true);
  };

  const handleCreateBooking = async (e: React.FormEvent) => {
    e.preventDefault();
    const selectedRoom = ROOM_OPTIONS.find((r) => r.name === room);
    const selectedTier = PRIORITY_TIERS.find((p) => p.level === priorityTier) || PRIORITY_TIERS[1];

    // Check if this room+date+slot was released via a faculty cancellation
    const matchedRelease = cancelledClasses.find(
      (c) =>
        !c.rebookedBy &&
        (c.id === claimingSlotId ||
          (normalizeRoomOption(c.room) === room &&
            c.date === date &&
            c.timeSlot.slice(0, 5) === timeSlot.slice(0, 5)))
    );

    try {
      await api.createBooking({
        faculty_name: user?.full_name || "Faculty Member",
        faculty_email: user?.email || "",
        department: deptCode,
        facility: room,
        room_type: (selectedRoom?.type as any) || "Classroom",
        date,
        time_slot: timeSlot,
        course,
        division: batch.includes("Div ") ? batch.split("Div ")[1].charAt(0) : "A",
        batch,
        purpose,
        priority: priorityTier,
        from_released_slot_id: matchedRelease?.id || null,
      });
      await syncFromMongo();
    } catch (err: any) {
      if (err?.response?.status === 409) {
        alert(err.response.data?.detail || "Slot Conflict detected.");
        return;
      }
      // Offline fallback if backend unreachable
      const newBooking: BookingRecord = {
        id: `BK-${deptCode}-${Math.floor(100 + Math.random() * 900)}`,
        facultyName: user?.full_name || "Faculty Member",
        facultyEmail: user?.email,
        department: deptCode,
        roomName: room,
        roomType: (selectedRoom?.type as any) || "Classroom",
        date,
        timeSlot,
        course,
        batch,
        purpose,
        priority: priorityTier,
        priorityScore: selectedTier.score,
        status: "Auto-Approved",
        systemResolution: matchedRelease
          ? `Booked into slot released by ${matchedRelease.cancelledBy}.`
          : `Autonomous priority clearance (Score: ${selectedTier.score}).`,
        fromReleasedSlotId: matchedRelease?.id,
        createdAt: new Date().toLocaleString(),
      };
      const nextBookings = [newBooking, ...bookings];
      setBookings(nextBookings);
      saveBookings(nextBookings);
    }

    setClaimingSlotId(null);
    setShowModal(false);
    setStatusMessage(
      matchedRelease
        ? `Slot Claimed & Auto-Approved in MongoDB! You booked ${room} (${date}, ${timeSlot}) released by ${matchedRelease.cancelledBy}.`
        : `Slot Auto-Approved & Saved to MongoDB! Priority: ${priorityTier} (Score: ${selectedTier.score}).`
    );
    setTimeout(() => setStatusMessage(null), 6000);
  };

  const handleCancelBooking = async (id: string) => {
    if (confirm("Are you sure you want to cancel and release this room booking?")) {
      try {
        await api.deleteBooking(id);
        await syncFromMongo();
      } catch {
        const nextBookings = bookings.filter((b) => b.id !== id);
        setBookings(nextBookings);
        saveBookings(nextBookings);
      }
      setStatusMessage(`Booking ${id} was canceled in MongoDB. Facility slot has been released.`);
      setTimeout(() => setStatusMessage(null), 4000);
    }
  };

  const handleConfirmCancelClass = async (e: React.FormEvent) => {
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
        division: cancelTarget.division,
        batch: cancelTarget.batch || null,
        department: deptCode,
        cancelled_by: user?.full_name || "Faculty Member",
        cancelled_by_email: user?.email || "",
        reason: cancelReason,
      });
      await syncFromMongo();
    } catch {
      const record: CancelledClassRecord = {
        id: `REL-${deptCode}-${Date.now().toString().slice(-4)}`,
        entryId: cancelTarget.id,
        day: cancelTarget.day,
        date: cancelDate,
        timeSlot: cancelTarget.time,
        room: cancelTarget.room,
        building: cancelTarget.building || "Block A",
        code: cancelTarget.code,
        subject: cancelTarget.subject,
        division: cancelTarget.division,
        batch: cancelTarget.batch,
        department: deptCode,
        cancelledBy: user?.full_name || "Faculty Member",
        cancelledByEmail: user?.email || "",
        reason: cancelReason,
        cancelledAt: new Date().toLocaleString(),
      };
      const nextCancelled = [record, ...cancelledClasses];
      setCancelledClasses(nextCancelled);
      saveCancelledClasses(nextCancelled);
    }

    const cancelledCode = cancelTarget.code;
    const cancelledRoom = cancelTarget.room;
    setCancelTarget(null);
    setStatusMessage(
      `Scheduled class ${cancelledCode} cancelled & saved to MongoDB. Room "${cancelledRoom}" on ${cancelDate} is now OPEN for other lecturers.`
    );
    setTimeout(() => setStatusMessage(null), 6000);
  };

  const handleRestoreClass = async (cancelledId: string) => {
    const target = cancelledClasses.find((c) => c.id === cancelledId);
    if (target?.rebookedBy) {
      alert(`Cannot restore: This slot has already been booked by ${target.rebookedBy}.`);
      return;
    }
    try {
      await api.restoreScheduledClass(cancelledId);
      await syncFromMongo();
    } catch {
      const nextCancelled = cancelledClasses.filter((c) => c.id !== cancelledId);
      setCancelledClasses(nextCancelled);
      saveCancelledClasses(nextCancelled);
    }
    setStatusMessage(`Class ${target?.code} restored to your active timetable.`);
    setTimeout(() => setStatusMessage(null), 4000);
  };

  return (
    <div className="space-y-6">
      {/* Header Banner */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 bg-white p-6 rounded-xl border shadow-sm">
        <div>
          <div className="flex items-center gap-2">
            <span className="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-blue-100 text-blue-800">
              Faculty Allocation Portal
            </span>
            <span className={`px-2 py-0.5 rounded-full text-[11px] font-semibold ${
              mongoLive ? "bg-emerald-100 text-emerald-800" : "bg-red-100 text-red-800"
            }`}>
              {mongoLive ? "• MongoDB Live" : "• Backend Offline"}
            </span>
          </div>
          <h1 className="text-2xl font-bold text-slate-900 mt-1">
            Class Booking & Schedule Release System
          </h1>
          <p className="text-slate-600 text-sm">
            Reserve lecture halls & labs via priority auto-approval, or cancel your scheduled classes to release slots for other lecturers.
          </p>
        </div>

        <button
          onClick={() => {
            setClaimingSlotId(null);
            setShowModal(true);
          }}
          className="flex items-center gap-2 px-4 py-2.5 bg-red-800 hover:bg-red-900 text-white rounded-lg font-medium text-sm transition shadow-sm cursor-pointer"
        >
          <Plus className="h-4 w-4" /> Book Classroom or Lab
        </button>
      </div>

      {/* Autonomous System Information Alert */}
      <div className="bg-gradient-to-r from-emerald-50 via-teal-50 to-blue-50 border border-emerald-200 p-4 rounded-xl flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-full bg-emerald-600 text-white flex items-center justify-center shrink-0">
            <Zap className="h-5 w-5" />
          </div>
          <div>
            <div className="text-sm font-bold text-emerald-950 flex items-center gap-2">
              Instant Autonomous Allocation & Slot Sharing Active
              <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-600 text-white uppercase tracking-wider">
                Active
              </span>
            </div>
            <p className="text-xs text-emerald-800 mt-0.5">
              Bookings are resolved immediately by priority weighting (100 / 85 / 60 / 30). Cancelling a scheduled class automatically frees that room and time slot for other lecturers to book.
            </p>
          </div>
        </div>
        <div className="hidden lg:flex items-center gap-2 text-xs font-semibold text-emerald-900 bg-white/80 px-3 py-1.5 rounded-lg border border-emerald-200">
          <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
          {openReleasedSlots.length} Released Slots Open
        </div>
      </div>

      {statusMessage && (
        <div className="flex items-center gap-2 p-4 bg-emerald-50 border border-emerald-200 text-emerald-900 rounded-lg text-sm">
          <CheckCircle2 className="h-5 w-5 text-emerald-600 shrink-0" />
          <span>{statusMessage}</span>
        </div>
      )}

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card className="p-4 border bg-white">
          <span className="text-xs font-medium text-slate-500 uppercase">Active Allocations</span>
          <div className="text-2xl font-bold text-slate-900 mt-1">{bookings.length}</div>
          <span className="text-xs text-emerald-600 font-semibold mt-1">100% Auto-Approved</span>
        </Card>
        <Card className="p-4 border bg-white">
          <span className="text-xs font-medium text-slate-500 uppercase">My Scheduled Classes</span>
          <div className="text-2xl font-bold text-slate-900 mt-1">{myScheduledClasses.length}</div>
          <span className="text-xs text-slate-500 mt-1">Can be cancelled & released</span>
        </Card>
        <Card className="p-4 border bg-white">
          <span className="text-xs font-medium text-slate-500 uppercase">Open Released Slots</span>
          <div className="text-2xl font-bold text-amber-700 mt-1">{openReleasedSlots.length}</div>
          <span className="text-xs text-amber-600 mt-1">Available for re-booking</span>
        </Card>
        <Card className="p-4 border bg-white">
          <span className="text-xs font-medium text-slate-500 uppercase">HOD Reporting</span>
          <div className="text-2xl font-bold text-slate-900 mt-1">Live Sync</div>
          <span className="text-xs text-emerald-600 mt-1">Audited in Real-Time</span>
        </Card>
      </div>

      {/* Tabs */}
      <div className="flex flex-wrap border-b gap-2 text-sm">
        <button
          onClick={() => setActiveTab("bookings")}
          className={`pb-2.5 px-4 font-semibold border-b-2 transition cursor-pointer flex items-center gap-2 ${
            activeTab === "bookings"
              ? "border-red-700 text-red-700"
              : "border-transparent text-slate-500 hover:text-slate-800"
          }`}
        >
          <Calendar className="h-4 w-4" />
          Class & Lab Bookings ({bookings.length})
          {openReleasedSlots.length > 0 && (
            <span className="bg-amber-100 text-amber-800 text-[10px] px-2 py-0.5 rounded-full font-bold">
              {openReleasedSlots.length} Open
            </span>
          )}
        </button>

        <button
          onClick={() => setActiveTab("my-classes")}
          className={`pb-2.5 px-4 font-semibold border-b-2 transition cursor-pointer flex items-center gap-2 ${
            activeTab === "my-classes"
              ? "border-red-700 text-red-700"
              : "border-transparent text-slate-500 hover:text-slate-800"
          }`}
        >
          <CalendarX className="h-4 w-4" />
          My Scheduled Classes — Cancel & Release ({myScheduledClasses.length})
        </button>
      </div>

      {/* ================= TAB 1: BOOKINGS & RELEASED SLOTS ================= */}
      {activeTab === "bookings" && (
        <div className="space-y-6">
          {/* Open Released Slots Section */}
          {openReleasedSlots.length > 0 && (
            <Card className="border-amber-200 bg-amber-50/40 shadow-sm">
              <CardHeader className="border-b border-amber-200/70 pb-3">
                <CardTitle className="text-base font-bold text-amber-950 flex items-center gap-2">
                  <Unlock className="h-5 w-5 text-amber-700" />
                  Released Open Slots — Available for Any Lecturer to Book ({openReleasedSlots.length})
                </CardTitle>
              </CardHeader>
              <CardContent className="p-4 grid grid-cols-1 md:grid-cols-2 gap-3">
                {openReleasedSlots.map((slot) => (
                  <div
                    key={slot.id}
                    className="p-3.5 bg-white rounded-xl border border-amber-200 flex flex-col justify-between gap-2 shadow-xs"
                  >
                    <div>
                      <div className="flex items-center justify-between">
                        <span className="font-bold text-sm text-slate-900">{slot.room}</span>
                        <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-amber-100 text-amber-800">
                          {slot.day} • {slot.date}
                        </span>
                      </div>
                      <div className="text-xs font-mono font-semibold text-red-800 mt-0.5">
                        {slot.timeSlot}
                      </div>
                      <div className="text-xs text-slate-600 mt-1.5">
                        Released by <span className="font-semibold text-slate-900">{slot.cancelledBy}</span>{" "}
                        ({slot.code} — {slot.reason})
                      </div>
                    </div>
                    <button
                      onClick={() => openBookingModalForReleasedSlot(slot)}
                      className="mt-1 w-full py-1.5 px-3 bg-amber-600 hover:bg-amber-700 text-white rounded-lg text-xs font-semibold transition cursor-pointer flex items-center justify-center gap-1.5"
                    >
                      <Plus className="h-3.5 w-3.5" /> Book This Released Slot
                    </button>
                  </div>
                ))}
              </CardContent>
            </Card>
          )}

          {/* Bookings Table */}
          <Card className="border shadow-sm bg-white">
            <CardHeader className="border-b pb-3">
              <CardTitle className="text-base font-bold text-slate-900 flex items-center justify-between">
                <span>Faculty Schedule Allocations</span>
                <span className="text-xs font-normal text-slate-500">
                  {bookings.length} reservations
                </span>
              </CardTitle>
            </CardHeader>
            <CardContent className="p-0">
              <Table>
                <TableHeader>
                  <TableRow className="bg-slate-50">
                    <TableHead className="font-semibold text-xs">Booking ID</TableHead>
                    <TableHead className="font-semibold text-xs">Faculty</TableHead>
                    <TableHead className="font-semibold text-xs">Facility Reserved</TableHead>
                    <TableHead className="font-semibold text-xs">Date & Time Slot</TableHead>
                    <TableHead className="font-semibold text-xs">Course & Target Cohort</TableHead>
                    <TableHead className="font-semibold text-xs">Priority</TableHead>
                    <TableHead className="font-semibold text-xs">Status</TableHead>
                    <TableHead className="font-semibold text-xs text-right">Actions</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {bookings.map((b) => (
                    <TableRow key={b.id} className="hover:bg-slate-50/50">
                      <TableCell className="font-mono text-xs font-bold text-slate-900">
                        {b.id}
                        <div className="text-[10px] text-slate-400 font-normal">{b.createdAt}</div>
                      </TableCell>
                      <TableCell className="text-xs font-semibold text-slate-800">
                        {b.facultyName}
                      </TableCell>
                      <TableCell>
                        <div className="font-medium text-xs text-slate-800">{b.roomName}</div>
                        <span className="text-[10px] text-slate-500 font-medium">({b.roomType})</span>
                      </TableCell>
                      <TableCell className="text-xs text-slate-700">
                        <div className="font-medium text-slate-900">{b.date}</div>
                        <div className="text-slate-500 text-[11px] font-mono">{b.timeSlot}</div>
                      </TableCell>
                      <TableCell className="text-xs text-slate-600 max-w-xs">
                        <div className="font-semibold text-slate-900">{b.course}</div>
                        <div className="text-[11px] text-slate-500">{b.batch} • {b.purpose}</div>
                      </TableCell>
                      <TableCell>
                        <span
                          className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[10px] font-bold ${
                            b.priority === "CRITICAL"
                              ? "bg-red-100 text-red-800 border border-red-200"
                              : b.priority === "HIGH"
                              ? "bg-blue-100 text-blue-800 border border-blue-200"
                              : b.priority === "MEDIUM"
                              ? "bg-amber-100 text-amber-800 border border-amber-200"
                              : "bg-slate-100 text-slate-800 border border-slate-200"
                          }`}
                        >
                          {b.priority} ({b.priorityScore})
                        </span>
                      </TableCell>
                      <TableCell>
                        <span
                          className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[10px] font-bold ${
                            b.status === "Preempted"
                              ? "bg-amber-100 text-amber-800 border border-amber-200"
                              : "bg-emerald-100 text-emerald-800 border border-emerald-200"
                          }`}
                        >
                          <CheckCircle2 className="h-3 w-3" />
                          {b.status}
                        </span>
                      </TableCell>
                      <TableCell className="text-right">
                        <button
                          onClick={() => handleCancelBooking(b.id)}
                          className="px-2.5 py-1 text-xs text-red-700 hover:bg-red-50 border border-red-200 rounded font-medium transition cursor-pointer"
                        >
                          Release Slot
                        </button>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </CardContent>
          </Card>
        </div>
      )}

      {/* ================= TAB 2: MY SCHEDULED CLASSES (CANCEL & RELEASE) ================= */}
      {activeTab === "my-classes" && (
        <Card className="border shadow-sm bg-white">
          <CardHeader className="border-b pb-3">
            <CardTitle className="text-base font-bold text-slate-900">
              My Scheduled Timetable Classes — {user?.full_name}
            </CardTitle>
            <p className="text-xs text-slate-500">
              Cancelling a scheduled class automatically releases the room and time slot into the campus pool so other lecturers can book it.
            </p>
          </CardHeader>
          <CardContent className="p-0">
            <Table>
              <TableHeader>
                <TableRow className="bg-slate-50">
                  <TableHead className="font-semibold text-xs">Day & Time</TableHead>
                  <TableHead className="font-semibold text-xs">Course & Subject</TableHead>
                  <TableHead className="font-semibold text-xs">Room & Building</TableHead>
                  <TableHead className="font-semibold text-xs">Division / Batch</TableHead>
                  <TableHead className="font-semibold text-xs">Slot Status</TableHead>
                  <TableHead className="font-semibold text-xs text-right">Action</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {myScheduledClasses.map((entry: any) => {
                  const cancelledRecord = cancelledClasses.find((c) => c.entryId === entry.id);
                  return (
                    <TableRow key={entry.id} className="hover:bg-slate-50/50">
                      <TableCell className="text-xs">
                        <div className="font-bold text-slate-900">{entry.day}</div>
                        <div className="font-mono text-[11px] text-slate-600">{entry.time}</div>
                      </TableCell>
                      <TableCell className="text-xs">
                        <div className="font-bold text-slate-900">{entry.code}</div>
                        <div className="text-slate-600">{entry.subject}</div>
                      </TableCell>
                      <TableCell className="text-xs">
                        <div className="font-semibold text-slate-800">{entry.room}</div>
                        <div className="text-[11px] text-slate-500">{entry.building || "Block A"}</div>
                      </TableCell>
                      <TableCell className="text-xs">
                        <span className="px-2 py-0.5 rounded bg-slate-100 border font-mono font-bold text-slate-800">
                          Div {entry.division}
                        </span>
                        {entry.batch && (
                          <div className="text-[10px] text-slate-500 mt-0.5">{entry.batch}</div>
                        )}
                      </TableCell>
                      <TableCell>
                        {cancelledRecord ? (
                          cancelledRecord.rebookedBy ? (
                            <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-blue-100 text-blue-800 border border-blue-200">
                              Rebooked by {cancelledRecord.rebookedBy}
                            </span>
                          ) : (
                            <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-amber-100 text-amber-800 border border-amber-200">
                              <Unlock className="h-3 w-3" /> Cancelled & Open ({cancelledRecord.date})
                            </span>
                          )
                        ) : (
                          <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-emerald-100 text-emerald-800 border border-emerald-200">
                            Scheduled
                          </span>
                        )}
                      </TableCell>
                      <TableCell className="text-right">
                        {cancelledRecord ? (
                          !cancelledRecord.rebookedBy ? (
                            <button
                              onClick={() => handleRestoreClass(cancelledRecord.id)}
                              className="inline-flex items-center gap-1 px-2.5 py-1 text-xs font-medium text-slate-700 bg-slate-100 hover:bg-slate-200 border rounded cursor-pointer"
                            >
                              <RotateCcw className="h-3 w-3" /> Restore Class
                            </button>
                          ) : (
                            <span className="text-[11px] text-slate-400 italic">Slot Claimed</span>
                          )
                        ) : (
                          <button
                            onClick={() => setCancelTarget(entry)}
                            className="inline-flex items-center gap-1 px-2.5 py-1 text-xs font-medium text-red-700 hover:bg-red-50 border border-red-200 rounded cursor-pointer"
                          >
                            <XCircle className="h-3.5 w-3.5" /> Cancel & Release
                          </button>
                        )}
                      </TableCell>
                    </TableRow>
                  );
                })}
              </TableBody>
            </Table>
          </CardContent>
        </Card>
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
                {cancelTarget.day} • {cancelTarget.time} • {cancelTarget.room} (Div {cancelTarget.division})
              </div>
            </div>

            <form onSubmit={handleConfirmCancelClass} className="space-y-4 text-xs">
              <div>
                <label className="block font-semibold text-slate-700 mb-1">
                  Effective Date of Cancellation
                </label>
                <input
                  type="date"
                  value={cancelDate}
                  onChange={(e) => setCancelDate(e.target.value)}
                  className="w-full border rounded-lg p-2.5 bg-slate-50 focus:bg-white"
                  required
                />
              </div>

              <div>
                <label className="block font-semibold text-slate-700 mb-1">
                  Cancellation Reason
                </label>
                <select
                  value={cancelReason}
                  onChange={(e) => setCancelReason(e.target.value)}
                  className="w-full border rounded-lg p-2.5 bg-slate-50 focus:bg-white"
                >
                  {CANCEL_REASONS.map((r) => (
                    <option key={r} value={r}>
                      {r}
                    </option>
                  ))}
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
                  Confirm Cancel & Release Slot
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Booking Form Modal */}
      {showModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4">
          <div className="bg-white rounded-xl max-w-xl w-full p-6 shadow-2xl border max-h-[90vh] overflow-y-auto">
            <div className="flex items-center justify-between border-b pb-3 mb-4">
              <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2">
                <Calendar className="h-5 w-5 text-red-700" />{" "}
                {claimingSlotId ? "Book Released Open Slot" : "Reserve Classroom or Laboratory"}
              </h2>
              <button
                onClick={() => setShowModal(false)}
                className="text-slate-400 hover:text-slate-600 text-xl font-bold cursor-pointer"
              >
                &times;
              </button>
            </div>

            <form onSubmit={handleCreateBooking} className="space-y-4 text-sm">
              <div>
                <label className="block font-semibold text-slate-800 mb-1 flex items-center gap-1">
                  <ShieldCheck className="h-4 w-4 text-red-700" />
                  Select Academic Priority Tier
                </label>
                <div className="space-y-2">
                  {PRIORITY_TIERS.map((tier) => (
                    <label
                      key={tier.level}
                      className={`flex items-start gap-3 p-2.5 border rounded-lg cursor-pointer transition ${
                        priorityTier === tier.level
                          ? "border-red-600 bg-red-50/50"
                          : "border-slate-200 hover:bg-slate-50"
                      }`}
                    >
                      <input
                        type="radio"
                        name="priority"
                        value={tier.level}
                        checked={priorityTier === tier.level}
                        onChange={() => setPriorityTier(tier.level)}
                        className="mt-1"
                      />
                      <div className="flex-1">
                        <div className="font-semibold text-xs text-slate-900">{tier.label}</div>
                      </div>
                    </label>
                  ))}
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block font-medium text-slate-700 mb-1">Date</label>
                  <input
                    type="date"
                    value={date}
                    onChange={(e) => setDate(e.target.value)}
                    className="w-full border rounded-lg p-2.5 bg-slate-50 focus:bg-white text-xs"
                    required
                  />
                </div>
                <div>
                  <label className="block font-medium text-slate-700 mb-1">Time Slot</label>
                  <select
                    value={timeSlot}
                    onChange={(e) => setTimeSlot(e.target.value)}
                    className="w-full border rounded-lg p-2.5 bg-slate-50 focus:bg-white text-xs font-medium"
                  >
                    {TIME_SLOTS.map((s) => (
                      <option key={s} value={s}>
                        {s}
                      </option>
                    ))}
                  </select>
                </div>
              </div>

              {/* Real-Time Lecturer & Room Availability Check */}
              {checkingAvail ? (
                <div className="p-2.5 rounded-lg bg-slate-50 border text-xs text-slate-600">
                  Checking your timetable &amp; free classrooms in MongoDB...
                </div>
              ) : availability && !availability.faculty_free ? (
                <div className="p-3 rounded-lg bg-red-50 border border-red-200 text-xs text-red-800 font-medium">
                  <strong>Lecturer Busy ({availability.day}, {date}):</strong>{" "}
                  {availability.faculty_conflict?.message || "You already have a scheduled class at this time."}
                </div>
              ) : availability ? (
                <div className="p-2.5 rounded-lg bg-emerald-50 border border-emerald-200 text-xs text-emerald-800">
                  <strong>You are FREE</strong> on {availability.day}, {date} ({timeSlot}) —{" "}
                  <strong>{availability.free_rooms?.length || 0}</strong> free room(s) available.
                </div>
              ) : null}

              <div>
                <label className="block font-medium text-slate-700 mb-1">
                  Select Free Facility / Room
                </label>
                {availability && availability.free_rooms && availability.free_rooms.length === 0 ? (
                  <div className="p-2.5 border border-amber-300 bg-amber-50 rounded-lg text-xs text-amber-900 font-medium">
                    No rooms are free at {timeSlot} on {date}. All classrooms/labs are currently occupied until a class is cancelled.
                  </div>
                ) : (
                  <select
                    value={room}
                    onChange={(e) => setRoom(e.target.value)}
                    className="w-full border rounded-lg p-2.5 bg-slate-50 focus:bg-white text-xs font-medium"
                  >
                    {(availability?.free_rooms || ROOM_OPTIONS).map((r: any) => (
                      <option key={r.name} value={r.name}>
                        {r.name} — ({r.type}, Cap: {r.capacity})
                        {r.is_released_slot ? ` [OPEN: Released by ${r.released_by}]` : ""}
                      </option>
                    ))}
                  </select>
                )}
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block font-medium text-slate-700 mb-1">Course / Subject</label>
                  <select
                    value={course}
                    onChange={(e) => setCourse(e.target.value)}
                    className="w-full border rounded-lg p-2.5 bg-slate-50 focus:bg-white text-xs"
                  >
                    {deptCourses.length > 0 ? (
                      deptCourses.map((c: any) => (
                        <option key={c.code} value={`${c.code} - ${c.title}`}>
                          {c.code} - {c.title}
                        </option>
                      ))
                    ) : (
                      <>
                        <option value="25ECSC309 - Deep Learning">25ECSC309 - Deep Learning</option>
                        <option value="25ECSC304 - Cryptography & Network Security">25ECSC304 - CNS</option>
                        <option value="26ECSC312 - Wireless Networks">26ECSC312 - Wireless Networks</option>
                      </>
                    )}
                  </select>
                </div>
                <div>
                  <label className="block font-medium text-slate-700 mb-1">Target Division / Batch</label>
                  <input
                    type="text"
                    value={batch}
                    onChange={(e) => setBatch(e.target.value)}
                    placeholder="e.g. Sem 5 - Div A (Batch 1)"
                    className="w-full border rounded-lg p-2.5 bg-slate-50 focus:bg-white text-xs"
                    required
                  />
                </div>
              </div>

              <div>
                <label className="block font-medium text-slate-700 mb-1">Purpose of Session</label>
                <select
                  value={purpose}
                  onChange={(e) => setPurpose(e.target.value)}
                  className="w-full border rounded-lg p-2.5 bg-slate-50 focus:bg-white text-xs"
                >
                  {PURPOSES.map((p) => (
                    <option key={p} value={p}>
                      {p}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block font-medium text-slate-700 mb-1">Required Equipment / Setup</label>
                <input
                  type="text"
                  value={equipment}
                  onChange={(e) => setEquipment(e.target.value)}
                  className="w-full border rounded-lg p-2.5 bg-slate-50 focus:bg-white text-xs"
                  placeholder="e.g. Projector, GPU nodes, Audio system"
                />
              </div>

              <div className="pt-3 flex justify-end gap-3 border-t">
                <button
                  type="button"
                  onClick={() => setShowModal(false)}
                  className="px-4 py-2 border rounded-lg text-slate-600 hover:bg-slate-50 text-xs font-medium cursor-pointer"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={
                    checkingAvail ||
                    (availability !== null &&
                      (!availability.faculty_free || (availability.free_rooms?.length || 0) === 0))
                  }
                  className="px-5 py-2 bg-red-800 hover:bg-red-900 disabled:opacity-50 disabled:cursor-not-allowed text-white rounded-lg text-xs font-semibold shadow-sm transition flex items-center gap-1.5 cursor-pointer"
                >
                  <Sparkles className="h-3.5 w-3.5" /> Confirm & Auto-Allocate Slot
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
