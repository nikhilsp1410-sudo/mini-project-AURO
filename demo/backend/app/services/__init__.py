"""
AURO Core Business Services for MongoDB.
"""

from typing import List, Optional, Dict, Any
from uuid import UUID
from datetime import datetime, timezone
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.db.repositories import (
    DepartmentRepository, FacultyRepository, StudentBatchRepository,
    CourseRepository, RoomRepository, LaboratoryRepository, EquipmentRepository,
    TimeSlotRepository, CourseOfferingRepository, FacultyAvailabilityRepository,
    ResourceUnavailabilityRepository, ScheduleVersionRepository, AssignmentRepository,
    SimulationRepository, AuditLogRepository, NotificationRepository,
    NotificationOutboxRepository, UserRepository
)
from app.db.models import User
from app.core.security import get_password_hash, verify_password
from app.schemas import UserCreate, UserUpdate
from app.dsa.conflict_detector import ConflictDetector


class ResourceService:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db
        self.departments = DepartmentRepository()
        self.faculty = FacultyRepository()
        self.batches = StudentBatchRepository()
        self.courses = CourseRepository()
        self.rooms = RoomRepository()
        self.laboratories = LaboratoryRepository()
        self.equipment = EquipmentRepository()
        self.time_slots = TimeSlotRepository()
        self.offerings = CourseOfferingRepository()
        self.faculty_availability = FacultyAvailabilityRepository()
        self.resource_unavailability = ResourceUnavailabilityRepository()


class ScheduleService:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db
        self.schedule_versions = ScheduleVersionRepository()
        self.assignments = AssignmentRepository()
        self.audit_logs = AuditLogRepository()
        self.detector = ConflictDetector()

    async def get_conflicts(self, schedule_version_id: Any) -> List[Dict[str, Any]]:
        assignments = await self.assignments.get_multi(
            self.db, query={"schedule_version_id": str(schedule_version_id)}, limit=5000
        )
        return self.detector.detect(assignments)

    async def log_audit(
        self, user_id: Any, action: str, entity_type: str,
        entity_id: Optional[Any] = None, previous_values: Optional[dict] = None,
        new_values: Optional[dict] = None, schedule_version_id: Optional[Any] = None
    ):
        await self.audit_logs.create(self.db, {
            "user_id": str(user_id),
            "action": action,
            "entity_type": entity_type,
            "entity_id": str(entity_id) if entity_id else None,
            "previous_values": previous_values,
            "new_values": new_values,
            "schedule_version_id": str(schedule_version_id) if schedule_version_id else None,
            "timestamp": datetime.now(timezone.utc)
        })


class SimulationService:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db
        self.simulations = SimulationRepository()
        self.schedule_versions = ScheduleVersionRepository()
        self.assignments = AssignmentRepository()

    async def create_simulation(
        self, base_version_id: Any, trigger_unavailability_id: Optional[Any],
        created_by: Any, objective_score: Optional[float] = None
    ):
        sim = await self.simulations.create(self.db, {
            "base_schedule_version_id": str(base_version_id),
            "trigger_unavailability_id": str(trigger_unavailability_id) if trigger_unavailability_id else None,
            "status": "running",
            "objective_score": objective_score,
            "created_by": str(created_by),
        })
        return sim

    async def complete_simulation(self, simulation_id: Any, objective_score: Optional[float] = None):
        sim = await self.simulations.update(self.db, simulation_id, {
            "status": "completed",
            "objective_score": objective_score,
            "completed_at": datetime.now(timezone.utc),
        })
        return sim


__all__ = ["ResourceService", "ScheduleService", "SimulationService"]
