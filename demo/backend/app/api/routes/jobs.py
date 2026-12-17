from fastapi import APIRouter, Depends, HTTPException, status
from app.api.deps import get_current_user, require_permission

router = APIRouter()


@router.get("/{job_id}")
async def get_job(job_id: str, current_user: dict = Depends(require_permission("*"))):
    return {"job_id": job_id, "status": "QUEUED"}


@router.post("/{job_id}/cancel")
async def cancel_job(job_id: str, current_user: dict = Depends(require_permission("*"))):
    return {"job_id": job_id, "status": "CANCELLED"}
