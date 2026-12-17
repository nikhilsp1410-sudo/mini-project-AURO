export interface User {
  user_id: string;
  full_name: string;
  email: string;
  role: string;
  department_id?: string;
  department?: string;
  division?: string;
  is_active: boolean;
  created_at: string;
}

export interface Department {
  department_id: string;
  department_name: string;
  department_code: string;
  created_at: string;
}

export interface Faculty {
  faculty_id: string;
  user_id: string;
  department_id: string;
  designation?: string;
  maximum_weekly_load: number;
}

export interface StudentBatch {
  batch_id: string;
  batch_name: string;
  department_id: string;
  semester: number;
  student_count: number;
  academic_year: string;
}

export interface Course {
  course_id: string;
  course_code: string;
  course_name: string;
  department_id: string;
  course_type: string;
  required_duration: number;
  requires_lab: boolean;
}

export interface Room {
  room_id: string;
  room_name: string;
  building?: string;
  capacity: number;
  room_type: string;
  is_active: boolean;
}

export interface Laboratory {
  laboratory_id: string;
  room_id: string;
  laboratory_name: string;
  laboratory_type?: string;
}

export interface Equipment {
  equipment_id: string;
  equipment_name: string;
  equipment_type?: string;
  quantity: number;
}

export interface TimeSlot {
  slot_id: string;
  day_of_week: number;
  start_time: string;
  end_time: string;
}

export interface CourseOffering {
  offering_id: string;
  course_id: string;
  faculty_id: string;
  batch_id: string;
  sessions_per_week: number;
}

export interface ScheduleVersion {
  schedule_version_id: string;
  version_number: number;
  status: string;
  created_by: string;
  created_at: string;
  approved_at?: string;
  description?: string;
}

export interface Assignment {
  assignment_id: string;
  schedule_version_id: string;
  offering_id: string;
  room_id: string;
  slot_id: string;
  session_date_or_day?: string;
  status: string;
}

export interface Simulation {
  simulation_id: string;
  base_schedule_version_id: string;
  trigger_unavailability_id?: string;
  status: string;
  objective_score?: number;
  created_by: string;
  created_at: string;
  completed_at?: string;
}

export interface AuditLog {
  audit_id: string;
  user_id: string;
  action: string;
  entity_type: string;
  entity_id?: string;
  previous_values?: any;
  new_values?: any;
  schedule_version_id?: string;
  timestamp: string;
}

export interface Notification {
  notification_id: string;
  user_id: string;
  title: string;
  message: string;
  notification_type: string;
  is_read: boolean;
  is_delivered: boolean;
  created_at: string;
}

export interface Conflict {
  type: string;
  assignment_id: string;
  conflicting_assignment_id?: string;
  room_id?: string;
  reason?: string;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
}

export interface ScheduleGenerateRequest {
  department_id?: string;
  year?: string;
  constraints?: Record<string, any>;
}

export interface SimulationApproveRequest {
  simulation_id: string;
}

export interface SimulationCommitRequest {
  simulation_id: string;
}

export interface MasterScheduleEntry {
  id: string;
  department: "CSE" | "ECE" | "MECH" | "CIVIL";
  year: "Y1" | "Y2" | "Y3" | "Y4";
  semester: string;
  division: "A" | "B" | "C" | "D";
  divisionKey: string;
  day: "Mon" | "Tue" | "Wed" | "Thu" | "Fri" | "Sat";
  time: string;
  duration: number;
  code: string;
  subject: string;
  faculty: string;
  room: string;
  building: string;
  type: "theory" | "lab" | "project" | "training";
  batch?: string;
}