from fastapi import APIRouter, Depends, HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import List, Dict, Any
from app.db.database import get_db
from app.db.repositories import AssignmentRepository, ScheduleVersionRepository
from app.services.schedule_service import ScheduleService
from app.api.deps import get_current_user, require_permission
from app.schemas import ScheduleGenerateRequest

router = APIRouter()


@router.post("/generate")
async def generate_schedule(request: ScheduleGenerateRequest, db: AsyncIOMotorDatabase = Depends(get_db), current_user: dict = Depends(require_permission("schedules:write"))):
    return {"message": "Schedule generation initiated", "department_id": str(request.department_id) if request.department_id else None}


@router.get("/")
async def list_schedules(db: AsyncIOMotorDatabase = Depends(get_db), current_user: dict = Depends(require_permission("schedules:read"))):
    repo = ScheduleVersionRepository()
    return await repo.get_multi(db)


@router.get("/{schedule_id}/conflicts")
async def get_conflicts(schedule_id: str, db: AsyncIOMotorDatabase = Depends(get_db), current_user: dict = Depends(require_permission("conflicts:read"))):
    service = ScheduleService(db)
    return await service.get_conflicts(schedule_id)
