from fastapi import APIRouter, Depends, HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.db.database import get_db
from app.db.repositories import StudentBatchRepository
from app.schemas import StudentBatchCreate, StudentBatchUpdate, StudentBatchResponse
from app.api.deps import get_current_user, require_permission

router = APIRouter()


@router.get("/", response_model=list[StudentBatchResponse])
async def list_batches(db: AsyncIOMotorDatabase = Depends(get_db), current_user: dict = Depends(require_permission("batches:read"))):
    repo = StudentBatchRepository()
    return await repo.get_multi(db)


@router.post("/", response_model=StudentBatchResponse, status_code=status.HTTP_201_CREATED)
async def create_batch(data: StudentBatchCreate, db: AsyncIOMotorDatabase = Depends(get_db), current_user: dict = Depends(require_permission("batches:write"))):
    repo = StudentBatchRepository()
    return await repo.create(db, data)


@router.get("/{batch_id}", response_model=StudentBatchResponse)
async def get_batch(batch_id: str, db: AsyncIOMotorDatabase = Depends(get_db), current_user: dict = Depends(require_permission("batches:read"))):
    repo = StudentBatchRepository()
    batch = await repo.get(db, batch_id)
    if not batch:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Batch not found")
    return batch


@router.put("/{batch_id}", response_model=StudentBatchResponse)
async def update_batch(batch_id: str, data: StudentBatchUpdate, db: AsyncIOMotorDatabase = Depends(get_db), current_user: dict = Depends(require_permission("batches:write"))):
    repo = StudentBatchRepository()
    batch = await repo.update(db, batch_id, data)
    if not batch:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Batch not found")
    return batch


@router.delete("/{batch_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_batch(batch_id: str, db: AsyncIOMotorDatabase = Depends(get_db), current_user: dict = Depends(require_permission("batches:write"))):
    repo = StudentBatchRepository()
    success = await repo.delete(db, batch_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Batch not found")
