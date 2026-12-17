from fastapi import APIRouter, Depends, HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.db.database import get_db
from app.db.repositories import LaboratoryRepository
from app.schemas import LaboratoryCreate, LaboratoryUpdate, LaboratoryResponse
from app.api.deps import get_current_user, require_permission

router = APIRouter()


@router.get("/", response_model=list[LaboratoryResponse])
async def list_laboratories(db: AsyncIOMotorDatabase = Depends(get_db), current_user: dict = Depends(require_permission("laboratories:read"))):
    repo = LaboratoryRepository()
    return await repo.get_multi(db)


@router.post("/", response_model=LaboratoryResponse, status_code=status.HTTP_201_CREATED)
async def create_laboratory(data: LaboratoryCreate, db: AsyncIOMotorDatabase = Depends(get_db), current_user: dict = Depends(require_permission("laboratories:write"))):
    repo = LaboratoryRepository()
    return await repo.create(db, data)


@router.get("/{lab_id}", response_model=LaboratoryResponse)
async def get_laboratory(lab_id: str, db: AsyncIOMotorDatabase = Depends(get_db), current_user: dict = Depends(require_permission("laboratories:read"))):
    repo = LaboratoryRepository()
    lab = await repo.get(db, lab_id)
    if not lab:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Laboratory not found")
    return lab


@router.put("/{lab_id}", response_model=LaboratoryResponse)
async def update_laboratory(lab_id: str, data: LaboratoryUpdate, db: AsyncIOMotorDatabase = Depends(get_db), current_user: dict = Depends(require_permission("laboratories:write"))):
    repo = LaboratoryRepository()
    lab = await repo.update(db, lab_id, data)
    if not lab:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Laboratory not found")
    return lab


@router.delete("/{lab_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_laboratory(lab_id: str, db: AsyncIOMotorDatabase = Depends(get_db), current_user: dict = Depends(require_permission("laboratories:write"))):
    repo = LaboratoryRepository()
    success = await repo.delete(db, lab_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Laboratory not found")
