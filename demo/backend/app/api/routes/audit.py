from fastapi import APIRouter, Depends, HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.db.database import get_db
from app.db.repositories import AuditLogRepository
from app.api.deps import get_current_user, require_permission
from app.schemas import AuditLogResponse

router = APIRouter()


@router.get("/", response_model=list[AuditLogResponse])
async def list_audit(db: AsyncIOMotorDatabase = Depends(get_db), current_user: dict = Depends(require_permission("*"))):
    repo = AuditLogRepository()
    return await repo.get_multi(db)
