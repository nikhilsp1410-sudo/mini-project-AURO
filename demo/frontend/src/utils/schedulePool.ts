// Shared client-side store (backed by localStorage) for:
// 1. Faculty-cancelled scheduled classes (which release room + time slots for other lecturers)
// 2. Faculty priority-based bookings

export interface CancelledClassRecord {
  id: string;
  entryId: string;
  day: string;
  date: string;
  timeSlot: string;
  room: string;
  building: string;
  code: string;
  subject: string;
  division: string;
  batch?: string;
  department: string;
  cancelledBy: string;
  cancelledByEmail: string;
  reason: string;
  cancelledAt: string;
  rebookedBy?: string;
  rebookedCourse?: string;
  rebookedBookingId?: string;
}

export interface BookingRecord {
  id: string;
  facultyName: string;
  facultyEmail?: string;
  department: string;
  roomName: string;
  roomType: "Classroom" | "Laboratory";
  date: string;
  timeSlot: string;
  course: string;
  batch: string;
  purpose: string;
  priority: "CRITICAL" | "HIGH" | "MEDIUM" | "LOW";
  priorityScore: number;
  status: "Auto-Approved" | "Preempted" | "Alternative Assigned";
  systemResolution: string;
  fromReleasedSlotId?: string;
  createdAt: string;
}

const CANCELLED_KEY = "auro_cancelled_classes_v1";
const BOOKINGS_KEY = "auro_faculty_bookings_v1";

export const INITIAL_BOOKINGS: BookingRecord[] = [
  {
    id: "BK-CSE-101",
    facultyName: "Dr. Salma Shahapur",
    facultyEmail: "salma@auro.edu",
    department: "CSE",
    roomName: "Data Science & AI Lab (A-2)",
    roomType: "Laboratory",
    date: "2026-11-27",
    timeSlot: "01:30 - 03:30 (2-Hr Lab Block)",
    course: "26ECSP309 - Deep Learning Lab",
    batch: "Sem 5 - Div A (Batch 1)",
    purpose: "PyTorch Model Training Practical Assessment",
    priority: "CRITICAL",
    priorityScore: 100,
    status: "Auto-Approved",
    systemResolution: "Autonomous priority match (Score: 100). Cleared via assessment preemption rule with zero collision.",
    createdAt: "2026-11-24 10:15 AM",
  },
  {
    id: "BK-CSE-102",
    facultyName: "Dr. Salma Shahapur",
    facultyEmail: "salma@auro.edu",
    department: "CSE",
    roomName: "Step Hall (Block A)",
    roomType: "Classroom",
    date: "2026-11-26",
    timeSlot: "08:00 - 09:00",
    course: "25ECSC309 - Deep Learning",
    batch: "Sem 5 - Div A",
    purpose: "Remedial Lecture & Doubt Clarification",
    priority: "MEDIUM",
    priorityScore: 60,
    status: "Auto-Approved",
    systemResolution: "Approved during early morning remedial headroom window.",
    createdAt: "2026-11-24 11:30 AM",
  },
  {
    id: "BK-CSE-103",
    facultyName: "Prof. Amey Muchandi",
    facultyEmail: "amey@auro.edu",
    department: "CSE",
    roomName: "Networks & OS Lab (A-3)",
    roomType: "Laboratory",
    date: "2026-11-28",
    timeSlot: "11:30 - 12:30",
    course: "26ECSC313 - Embedded Systems",
    batch: "Sem 5 - Div B",
    purpose: "ARM Cortex Architecture & Interfacing",
    priority: "HIGH",
    priorityScore: 85,
    status: "Auto-Approved",
    systemResolution: "Zero schedule clash. Autonomous priority clearance logged to HOD.",
    createdAt: "2026-11-23 04:20 PM",
  },
];

export function loadCancelledClasses(): CancelledClassRecord[] {
  try {
    const raw = localStorage.getItem(CANCELLED_KEY);
    if (!raw) return [];
    return JSON.parse(raw);
  } catch {
    return [];
  }
}

export function saveCancelledClasses(records: CancelledClassRecord[]): void {
  localStorage.setItem(CANCELLED_KEY, JSON.stringify(records));
}

export function loadBookings(): BookingRecord[] {
  try {
    const raw = localStorage.getItem(BOOKINGS_KEY);
    if (!raw) return INITIAL_BOOKINGS;
    return JSON.parse(raw);
  } catch {
    return INITIAL_BOOKINGS;
  }
}

export function saveBookings(records: BookingRecord[]): void {
  localStorage.setItem(BOOKINGS_KEY, JSON.stringify(records));
}
