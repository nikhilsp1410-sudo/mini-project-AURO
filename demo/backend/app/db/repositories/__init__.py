"""
MongoDB Repositories Package for AURO.

Provides generic and specialized CRUD data access classes backed by Motor (AsyncIOMotorDatabase).
"""

from typing import TypeVar, Generic, Type, Optional, List, Any, Dict
from datetime import datetime, timezone
import uuid
from motor.motor_asyncio import AsyncIOMotorDatabase

CreateSchemaType = TypeVar("CreateSchemaType")
UpdateSchemaType = TypeVar("UpdateSchemaType")


class BaseRepository(Generic[CreateSchemaType, UpdateSchemaType]):
    """
    Generic async MongoDB collection repository.
    Supports standard CRUD operations with document ID normalization.
    """

    def __init__(self, collection_name: str, id_field: str = "id"):
        self.collection_name = collection_name
        self.id_field = id_field

    def _normalize_doc(self, doc: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """Normalize MongoDB _id and UUID fields to strings."""
        if not doc:
            return None
        res = dict(doc)
        if "_id" in res:
            res["_id"] = str(res["_id"])
        if self.id_field in res and res[self.id_field] is not None:
            res[self.id_field] = str(res[self.id_field])
        return res

    async def get(self, db: AsyncIOMotorDatabase, id_val: Any) -> Optional[Dict[str, Any]]:
        col = db[self.collection_name]
        query = {self.id_field: str(id_val)}
        doc = await col.find_one(query)
        if not doc:
            try:
                from bson import ObjectId
                doc = await col.find_one({"_id": ObjectId(str(id_val))})
            except Exception:
                pass
        return self._normalize_doc(doc)

    async def find_one(self, db: AsyncIOMotorDatabase, query: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        col = db[self.collection_name]
        doc = await col.find_one(query)
        return self._normalize_doc(doc)

    async def get_multi(
        self, db: AsyncIOMotorDatabase, skip: int = 0, limit: int = 100, query: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        col = db[self.collection_name]
        q = query or {}
        cursor = col.find(q).skip(skip).limit(limit)
        docs = await cursor.to_list(length=limit)
        return [self._normalize_doc(d) for d in docs]

    async def create(self, db: AsyncIOMotorDatabase, obj_in: Any) -> Dict[str, Any]:
        col = db[self.collection_name]
        if hasattr(obj_in, "model_dump"):
            data = obj_in.model_dump()
        elif hasattr(obj_in, "dict"):
            data = obj_in.dict()
        elif isinstance(obj_in, dict):
            data = dict(obj_in)
        else:
            data = {}

        if self.id_field not in data or not data[self.id_field]:
            data[self.id_field] = str(uuid.uuid4())
        else:
            data[self.id_field] = str(data[self.id_field])

        for k, v in list(data.items()):
            if isinstance(v, uuid.UUID):
                data[k] = str(v)

        if "created_at" not in data or data["created_at"] is None:
            data["created_at"] = datetime.now(timezone.utc)

        await col.insert_one(data)
        return self._normalize_doc(data)

    async def update(
        self, db: AsyncIOMotorDatabase, id_val: Any, obj_in: Any
    ) -> Optional[Dict[str, Any]]:
        col = db[self.collection_name]
        if hasattr(obj_in, "model_dump"):
            update_data = obj_in.model_dump(exclude_unset=True)
        elif hasattr(obj_in, "dict"):
            update_data = obj_in.dict(exclude_unset=True)
        elif isinstance(obj_in, dict):
            update_data = dict(obj_in)
        else:
            update_data = {}

        for k, v in list(update_data.items()):
            if isinstance(v, uuid.UUID):
                update_data[k] = str(v)

        update_data["updated_at"] = datetime.now(timezone.utc)

        query = {self.id_field: str(id_val)}
        result = await col.find_one_and_update(
            query,
            {"$set": update_data},
            return_document=True
        )
        return self._normalize_doc(result)

    async def delete(self, db: AsyncIOMotorDatabase, id_val: Any) -> bool:
        col = db[self.collection_name]
        query = {self.id_field: str(id_val)}
        res = await col.delete_one(query)
        return res.deleted_count > 0


class DepartmentRepository(BaseRepository):
    def __init__(self):
        super().__init__(collection_name="departments", id_field="department_id")

    async def get_by_code(self, db: AsyncIOMotorDatabase, department_code: str):
        return await self.find_one(db, {"department_code": department_code})


class UserRepository(BaseRepository):
    def __init__(self):
        super().__init__(collection_name="users", id_field="user_id")

    async def get_by_email(self, db: AsyncIOMotorDatabase, email: str):
        return await self.find_one(db, {"email": email})


class FacultyRepository(BaseRepository):
    def __init__(self):
        super().__init__(collection_name="faculty", id_field="faculty_id")

    async def get_by_user(self, db: AsyncIOMotorDatabase, user_id: Any):
        return await self.find_one(db, {"user_id": str(user_id)})


class StudentBatchRepository(BaseRepository):
    def __init__(self):
        super().__init__(collection_name="student_batches", id_field="batch_id")


class CourseRepository(BaseRepository):
    def __init__(self):
        super().__init__(collection_name="courses", id_field="course_id")

    async def get_by_code(self, db: AsyncIOMotorDatabase, course_code: str):
        return await self.find_one(db, {"course_code": course_code})


class RoomRepository(BaseRepository):
    def __init__(self):
        super().__init__(collection_name="rooms", id_field="room_id")


class LaboratoryRepository(BaseRepository):
    def __init__(self):
        super().__init__(collection_name="laboratories", id_field="laboratory_id")


class EquipmentRepository(BaseRepository):
    def __init__(self):
        super().__init__(collection_name="equipment", id_field="equipment_id")


class TimeSlotRepository(BaseRepository):
    def __init__(self):
        super().__init__(collection_name="time_slots", id_field="slot_id")


class CourseOfferingRepository(BaseRepository):
    def __init__(self):
        super().__init__(collection_name="course_offerings", id_field="offering_id")


class FacultyAvailabilityRepository(BaseRepository):
    def __init__(self):
        super().__init__(collection_name="faculty_availability", id_field="availability_id")


class ResourceUnavailabilityRepository(BaseRepository):
    def __init__(self):
        super().__init__(collection_name="resource_unavailability", id_field="unavailability_id")


class ScheduleVersionRepository(BaseRepository):
    def __init__(self):
        super().__init__(collection_name="schedule_versions", id_field="schedule_version_id")


class AssignmentRepository(BaseRepository):
    def __init__(self):
        super().__init__(collection_name="assignments", id_field="assignment_id")

    async def get_by_schedule_version(self, db: AsyncIOMotorDatabase, version_id: Any):
        return await self.get_multi(db, query={"schedule_version_id": str(version_id)}, limit=5000)


class SimulationRepository(BaseRepository):
    def __init__(self):
        super().__init__(collection_name="simulations", id_field="simulation_id")


class AuditLogRepository(BaseRepository):
    def __init__(self):
        super().__init__(collection_name="audit_logs", id_field="audit_id")


class NotificationRepository(BaseRepository):
    def __init__(self):
        super().__init__(collection_name="notifications", id_field="notification_id")


class NotificationOutboxRepository(BaseRepository):
    def __init__(self):
        super().__init__(collection_name="notification_outbox", id_field="outbox_id")


__all__ = [
    "BaseRepository",
    "DepartmentRepository",
    "UserRepository",
    "FacultyRepository",
    "StudentBatchRepository",
    "CourseRepository",
    "RoomRepository",
    "LaboratoryRepository",
    "EquipmentRepository",
    "TimeSlotRepository",
    "CourseOfferingRepository",
    "FacultyAvailabilityRepository",
    "ResourceUnavailabilityRepository",
    "ScheduleVersionRepository",
    "AssignmentRepository",
    "SimulationRepository",
    "AuditLogRepository",
    "NotificationRepository",
    "NotificationOutboxRepository",
]
