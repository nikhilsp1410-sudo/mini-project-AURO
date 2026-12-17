from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any, Union
from datetime import datetime
from uuid import UUID

# Use str for email compatibility without forcing email-validator
EmailStr = str


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    email: Optional[str] = None


class UserBase(BaseModel):
    full_name: str
    email: EmailStr
    role: str
    department_id: Optional[Union[UUID, str]] = None
    department: Optional[str] = None
    division: Optional[str] = None
    designation: Optional[str] = None
    is_active: bool = True


class UserCreate(UserBase):
    password: str


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    email: Optional[EmailStr] = None
    role: Optional[str] = None
    department_id: Optional[Union[UUID, str]] = None
    department: Optional[str] = None
    division: Optional[str] = None
    is_active: Optional[bool] = None


class UserResponse(UserBase):
    user_id: Union[UUID, str]
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class DepartmentBase(BaseModel):
    department_name: str
    department_code: str


class DepartmentCreate(DepartmentBase):
    pass


class DepartmentUpdate(BaseModel):
    department_name: Optional[str] = None
    department_code: Optional[str] = None


class DepartmentResponse(DepartmentBase):
    department_id: UUID
    created_at: datetime

    class Config:
        from_attributes = True


class FacultyBase(BaseModel):
    user_id: UUID
    department_id: UUID
    designation: Optional[str] = None
    maximum_weekly_load: int = 20


class FacultyCreate(FacultyBase):
    pass


class FacultyUpdate(BaseModel):
    designation: Optional[str] = None
    maximum_weekly_load: Optional[int] = None


class FacultyResponse(FacultyBase):
    faculty_id: UUID

    class Config:
        from_attributes = True


class StudentBatchBase(BaseModel):
    batch_name: str
    department_id: UUID
    semester: int
    student_count: int
    academic_year: str


class StudentBatchCreate(StudentBatchBase):
    pass


class StudentBatchUpdate(BaseModel):
    batch_name: Optional[str] = None
    department_id: Optional[UUID] = None
    semester: Optional[int] = None
    student_count: Optional[int] = None
    academic_year: Optional[str] = None


class StudentBatchResponse(StudentBatchBase):
    batch_id: UUID

    class Config:
        from_attributes = True


class CourseBase(BaseModel):
    course_code: str
    course_name: str
    department_id: UUID
    course_type: str
    required_duration: int
    requires_lab: bool = False


class CourseCreate(CourseBase):
    pass


class CourseUpdate(BaseModel):
    course_code: Optional[str] = None
    course_name: Optional[str] = None
    department_id: Optional[UUID] = None
    course_type: Optional[str] = None
    required_duration: Optional[int] = None
    requires_lab: Optional[bool] = None


class CourseResponse(CourseBase):
    course_id: UUID

    class Config:
        from_attributes = True


class RoomBase(BaseModel):
    room_name: str
    building: Optional[str] = None
    capacity: int
    room_type: str
    is_active: bool = True


class RoomCreate(RoomBase):
    pass


class RoomUpdate(BaseModel):
    room_name: Optional[str] = None
    building: Optional[str] = None
    capacity: Optional[int] = None
    room_type: Optional[str] = None
    is_active: Optional[bool] = None


class RoomResponse(RoomBase):
    room_id: UUID

    class Config:
        from_attributes = True


class LaboratoryBase(BaseModel):
    room_id: UUID
    laboratory_name: str
    laboratory_type: Optional[str] = None


class LaboratoryCreate(LaboratoryBase):
    pass


class LaboratoryUpdate(BaseModel):
    laboratory_name: Optional[str] = None
    laboratory_type: Optional[str] = None


class LaboratoryResponse(LaboratoryBase):
    laboratory_id: UUID

    class Config:
        from_attributes = True


class EquipmentBase(BaseModel):
    equipment_name: str
    equipment_type: Optional[str] = None
    quantity: int = 1


class EquipmentCreate(EquipmentBase):
    pass


class EquipmentUpdate(BaseModel):
    equipment_name: Optional[str] = None
    equipment_type: Optional[str] = None
    quantity: Optional[int] = None


class EquipmentResponse(EquipmentBase):
    equipment_id: UUID

    class Config:
        from_attributes = True


class TimeSlotBase(BaseModel):
    day_of_week: int
    start_time: str
    end_time: str


class TimeSlotCreate(TimeSlotBase):
    pass


class TimeSlotResponse(TimeSlotBase):
    slot_id: UUID

    class Config:
        from_attributes = True


class CourseOfferingBase(BaseModel):
    course_id: UUID
    faculty_id: UUID
    batch_id: UUID
    sessions_per_week: int = 1


class CourseOfferingCreate(CourseOfferingBase):
    pass


class CourseOfferingUpdate(BaseModel):
    course_id: Optional[UUID] = None
    faculty_id: Optional[UUID] = None
    batch_id: Optional[UUID] = None
    sessions_per_week: Optional[int] = None


class CourseOfferingResponse(CourseOfferingBase):
    offering_id: UUID

    class Config:
        from_attributes = True


class FacultyAvailabilityBase(BaseModel):
    faculty_id: UUID
    slot_id: UUID
    is_available: bool = True


class FacultyAvailabilityCreate(FacultyAvailabilityBase):
    pass


class FacultyAvailabilityUpdate(BaseModel):
    is_available: Optional[bool] = None


class FacultyAvailabilityResponse(FacultyAvailabilityBase):
    availability_id: UUID

    class Config:
        from_attributes = True


class ResourceUnavailabilityBase(BaseModel):
    resource_type: str
    resource_id: UUID
    start_datetime: datetime
    end_datetime: datetime
    reason: Optional[str] = None


class ResourceUnavailabilityCreate(ResourceUnavailabilityBase):
    pass


class ResourceUnavailabilityResponse(ResourceUnavailabilityBase):
    unavailability_id: UUID
    created_by: UUID
    created_at: datetime

    class Config:
        from_attributes = True


class ScheduleVersionBase(BaseModel):
    version_number: int
    status: str
    description: Optional[str] = None


class ScheduleVersionCreate(ScheduleVersionBase):
    pass


class ScheduleVersionResponse(ScheduleVersionBase):
    schedule_version_id: UUID
    created_by: UUID
    created_at: datetime
    approved_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class AssignmentBase(BaseModel):
    offering_id: UUID
    room_id: UUID
    slot_id: UUID
    session_date_or_day: Optional[str] = None
    status: str = "assigned"


class AssignmentCreate(AssignmentBase):
    pass


class AssignmentResponse(AssignmentBase):
    assignment_id: UUID
    schedule_version_id: UUID

    class Config:
        from_attributes = True


class SimulationBase(BaseModel):
    base_schedule_version_id: UUID
    trigger_unavailability_id: Optional[UUID] = None
    status: str = "pending"
    objective_score: Optional[float] = None


class SimulationCreate(SimulationBase):
    pass


class SimulationResponse(SimulationBase):
    simulation_id: UUID
    created_by: UUID
    created_at: datetime
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class SimulationAssignmentBase(BaseModel):
    offering_id: UUID
    proposed_room_id: Optional[UUID] = None
    proposed_slot_id: Optional[UUID] = None
    is_changed: bool = False
    is_conflict: bool = False
    conflict_reason: Optional[str] = None


class SimulationAssignmentResponse(SimulationAssignmentBase):
    simulation_assignment_id: UUID
    simulation_id: UUID

    class Config:
        from_attributes = True


class AuditLogBase(BaseModel):
    user_id: UUID
    action: str
    entity_type: str
    entity_id: Optional[UUID] = None
    previous_values: Optional[Dict[str, Any]] = None
    new_values: Optional[Dict[str, Any]] = None
    schedule_version_id: Optional[UUID] = None


class AuditLogResponse(AuditLogBase):
    audit_id: UUID
    timestamp: datetime

    class Config:
        from_attributes = True


class NotificationBase(BaseModel):
    user_id: UUID
    title: str
    message: str
    notification_type: str


class NotificationCreate(NotificationBase):
    pass


class NotificationResponse(NotificationBase):
    notification_id: UUID
    is_read: bool
    is_delivered: bool
    created_at: datetime

    class Config:
        from_attributes = True


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class ScheduleGenerateRequest(BaseModel):
    department_id: Optional[UUID] = None
    year: Optional[str] = None
    constraints: Optional[Dict[str, Any]] = None


class SimulationApproveRequest(BaseModel):
    simulation_id: UUID


class SimulationCommitRequest(BaseModel):
    simulation_id: UUID