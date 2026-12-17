from fastapi import APIRouter, Depends, HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.db.database import get_db
from app.db.repositories import EquipmentRepository
from app.schemas import EquipmentCreate, EquipmentUpdate, EquipmentResponse
from app.api.deps import get_current_user, require_permission

router = APIRouter()


@router.get("/", response_model=list[EquipmentResponse])
async def list_equipment(db: AsyncIOMotorDatabase = Depends(get_db), current_user: dict = Depends(require_permission("equipment:read"))):
    repo = EquipmentRepository()
    return await repo.get_multi(db)


@router.post("/", response_model=EquipmentResponse, status_code=status.HTTP_201_CREATED)
async def create_equipment(data: EquipmentCreate, db: AsyncIOMotorDatabase = Depends(get_db), current_user: dict = Depends(require_permission("equipment:write"))):
    repo = EquipmentRepository()
    return await repo.create(db, data)


@router.get("/{eq_id}", response_model=EquipmentResponse)
async def get_equipment(eq_id: str, db: AsyncIOMotorDatabase = Depends(get_db), current_user: dict = Depends(require_permission("equipment:read"))):
    repo = EquipmentRepository()
    eq = await repo.get(db, eq_id)
    if not eq:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Equipment not found")
    return eq


@router.put("/{eq_id}", response_model=EquipmentResponse)
async def update_equipment(eq_id: str, data: EquipmentUpdate, db: AsyncIOMotorDatabase = Depends(get_db), current_user: dict = Depends(require_permission("equipment:write"))):
    repo = EquipmentRepository()
    eq = await repo.update(db, eq_id, data)
    if not eq:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Equipment not found")
    return eq


@router.delete("/{eq_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_equipment(eq_id: str, db: AsyncIOMotorDatabase = Depends(get_db), current_user: dict = Depends(require_permission("equipment:write"))):
    repo = EquipmentRepository()
    success = await repo.delete(db, eq_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Equipment not found")
