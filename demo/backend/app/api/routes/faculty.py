from fastapi import APIRouter, Depends, HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.db.database import get_db
from app.db.repositories import FacultyRepository
from app.schemas import FacultyCreate, FacultyUpdate, FacultyResponse
from app.api.deps import get_current_user, require_permission

router = APIRouter()


@router.get("/", response_model=list[FacultyResponse])
async def list_faculty(db: AsyncIOMotorDatabase = Depends(get_db), current_user: dict = Depends(require_permission("faculty:read"))):
    repo = FacultyRepository()
    return await repo.get_multi(db)


@router.post("/", response_model=FacultyResponse, status_code=status.HTTP_201_CREATED)
async def create_faculty(data: FacultyCreate, db: AsyncIOMotorDatabase = Depends(get_db), current_user: dict = Depends(require_permission("faculty:write"))):
    repo = FacultyRepository()
    return await repo.create(db, data)


@router.get("/{faculty_id}", response_model=FacultyResponse)
async def get_faculty(faculty_id: str, db: AsyncIOMotorDatabase = Depends(get_db), current_user: dict = Depends(require_permission("faculty:read"))):
    repo = FacultyRepository()
    fac = await repo.get(db, faculty_id)
    if not fac:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Faculty not found")
    return fac


@router.put("/{faculty_id}", response_model=FacultyResponse)
async def update_faculty(faculty_id: str, data: FacultyUpdate, db: AsyncIOMotorDatabase = Depends(get_db), current_user: dict = Depends(require_permission("faculty:write"))):
    repo = FacultyRepository()
    fac = await repo.update(db, faculty_id, data)
    if not fac:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Faculty not found")
    return fac


@router.delete("/{faculty_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_faculty(faculty_id: str, db: AsyncIOMotorDatabase = Depends(get_db), current_user: dict = Depends(require_permission("faculty:write"))):
    repo = FacultyRepository()
    success = await repo.delete(db, faculty_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Faculty not found")
