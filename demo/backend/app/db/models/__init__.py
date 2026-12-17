"""
MongoDB Document Models for AURO.

Defines Pydantic models representing university entities stored as MongoDB BSON/JSON documents.
"""

from datetime import datetime, timezone
from typing import Optional, List, Dict, Any, Union
from uuid import UUID, uuid4
from pydantic import BaseModel, Field

# Use str for email compatibility without forcing email-validator
EmailStr = str


class MongoBaseModel(BaseModel):
    """Base model supporting flexible dictionary access and string UUIDs."""
    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        extra = "allow"

    def to_mongo(self) -> Dict[str, Any]:
        data = self.model_dump()
        for k, v in list(data.items()):
            if isinstance(v, UUID):
                data[k] = str(v)
        return data


class Department(MongoBaseModel):
    department_id: Union[UUID, str] = Field(default_factory=lambda: str(uuid4()))
    department_name: str
    department_code: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class User(MongoBaseModel):
    user_id: Union[UUID, str] = Field(default_factory=lambda: str(uuid4()))
    full_name: str
    email: EmailStr
    password_hash: str
    role: str
    department_id: Optional[Union[UUID, str]] = None
    is_active: bool = True
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class Faculty(MongoBaseModel):
    faculty_id: Union[UUID, str] = Field(default_factory=lambda: str(uuid4()))
    user_id: Union[UUID, str]
    department_id: Union[UUID, str]
    designation: Optional[str] = None
    maximum_weekly_load: int = 20
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class StudentBatch(MongoBaseModel):
    batch_id: Union[UUID, str] = Field(default_factory=lambda: str(uuid4()))
    batch_name: str
    department_id: Union[UUID, str]
    semester: int
    student_count: int
    academic_year: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class Course(MongoBaseModel):
    course_id: Union[UUID, str] = Field(default_factory=lambda: str(uuid4()))
    course_code: str
    course_name: str
    department_id: Union[UUID, str]
    course_type: str = "theory"
    required_duration: int = 1
    requires_lab: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class Room(MongoBaseModel):
    room_id: Union[UUID, str] = Field(default_factory=lambda: str(uuid4()))
    room_name: str
    building: Optional[str] = None
    capacity: int = 60
    room_type: str = "classroom"
    is_active: bool = True
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class Laboratory(MongoBaseModel):
    laboratory_id: Union[UUID, str] = Field(default_factory=lambda: str(uuid4()))
    room_id: Union[UUID, str]
    laboratory_name: str
    laboratory_type: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class Equipment(MongoBaseModel):
    equipment_id: Union[UUID, str] = Field(default_factory=lambda: str(uuid4()))
    equipment_name: str
    equipment_type: Optional[str] = None
    quantity: int = 1
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class RoomEquipment(MongoBaseModel):
    room_id: Union[UUID, str]
    equipment_id: Union[UUID, str]
    available_quantity: int = 0


class TimeSlot(MongoBaseModel):
    slot_id: Union[UUID, str] = Field(default_factory=lambda: str(uuid4()))
    day_of_week: int
    start_time: str
    end_time: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class CourseOffering(MongoBaseModel):
    offering_id: Union[UUID, str] = Field(default_factory=lambda: str(uuid4()))
    course_id: Union[UUID, str]
    faculty_id: Union[UUID, str]
    batch_id: Union[UUID, str]
    sessions_per_week: int = 1
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class FacultyAvailability(MongoBaseModel):
    availability_id: Union[UUID, str] = Field(default_factory=lambda: str(uuid4()))
    faculty_id: Union[UUID, str]
    slot_id: Union[UUID, str]
    is_available: bool = True


class ResourceUnavailability(MongoBaseModel):
    unavailability_id: Union[UUID, str] = Field(default_factory=lambda: str(uuid4()))
    resource_type: str
    resource_id: Union[UUID, str]
    start_datetime: datetime
    end_datetime: datetime
    reason: Optional[str] = None
    created_by: Union[UUID, str]
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ScheduleVersion(MongoBaseModel):
    schedule_version_id: Union[UUID, str] = Field(default_factory=lambda: str(uuid4()))
    version_number: int = 1
    status: str = "draft"  # draft, active, archived, simulated
    created_by: Union[UUID, str]
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    approved_at: Optional[datetime] = None
    description: Optional[str] = None


class Assignment(MongoBaseModel):
    assignment_id: Union[UUID, str] = Field(default_factory=lambda: str(uuid4()))
    schedule_version_id: Union[UUID, str]
    offering_id: Optional[Union[UUID, str]] = None
    room_id: Union[UUID, str]
    slot_id: Union[UUID, str]
    session_date_or_day: Optional[str] = None
    status: str = "assigned"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class Simulation(MongoBaseModel):
    simulation_id: Union[UUID, str] = Field(default_factory=lambda: str(uuid4()))
    base_schedule_version_id: Union[UUID, str]
    trigger_unavailability_id: Optional[Union[UUID, str]] = None
    status: str = "pending"
    objective_score: Optional[float] = None
    created_by: Union[UUID, str]
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    completed_at: Optional[datetime] = None


class SimulationAssignment(MongoBaseModel):
    simulation_assignment_id: Union[UUID, str] = Field(default_factory=lambda: str(uuid4()))
    simulation_id: Union[UUID, str]
    offering_id: Union[UUID, str]
    proposed_room_id: Optional[Union[UUID, str]] = None
    proposed_slot_id: Optional[Union[UUID, str]] = None
    is_changed: bool = False
    is_conflict: bool = False
    conflict_reason: Optional[str] = None


class AuditLog(MongoBaseModel):
    audit_id: Union[UUID, str] = Field(default_factory=lambda: str(uuid4()))
    user_id: Union[UUID, str]
    action: str
    entity_type: str
    entity_id: Optional[Union[UUID, str]] = None
    previous_values: Optional[Dict[str, Any]] = None
    new_values: Optional[Dict[str, Any]] = None
    schedule_version_id: Optional[Union[UUID, str]] = None
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class Notification(MongoBaseModel):
    notification_id: Union[UUID, str] = Field(default_factory=lambda: str(uuid4()))
    user_id: Union[UUID, str]
    title: str
    message: str
    notification_type: str
    is_read: bool = False
    is_delivered: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    delivered_at: Optional[datetime] = None


class NotificationOutbox(MongoBaseModel):
    outbox_id: Union[UUID, str] = Field(default_factory=lambda: str(uuid4()))
    user_id: Union[UUID, str]
    title: str
    message: str
    notification_type: str
    schedule_version_id: Optional[Union[UUID, str]] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    processed_at: Optional[datetime] = None
    retry_count: int = 0
    status: str = "pending"
