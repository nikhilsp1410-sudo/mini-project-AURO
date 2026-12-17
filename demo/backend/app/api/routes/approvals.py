from fastapi import APIRouter, Depends, HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.db.database import get_db
from app.api.deps import get_current_user, require_permission

router = APIRouter()


@router.post("/{sim_id}/approve")
async def approve_simulation(sim_id: str, current_user: dict = Depends(require_permission("simulations:write"))):
    return {"simulation_id": sim_id, "status": "approved", "approved_by": str(current_user["user_id"])}


@router.post("/{sim_id}/commit")
async def commit_simulation(sim_id: str, current_user: dict = Depends(require_permission("simulations:write"))):
    return {"simulation_id": sim_id, "status": "committed", "committed_by": str(current_user["user_id"])}
