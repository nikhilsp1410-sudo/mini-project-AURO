from fastapi import APIRouter, Depends, HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.db.database import get_db
from app.db.repositories import DepartmentRepository
from app.schemas import DepartmentCreate, DepartmentUpdate, DepartmentResponse
from app.api.deps import get_current_user, require_permission

router = APIRouter()


@router.get("/", response_model=list[DepartmentResponse])
async def list_departments(db: AsyncIOMotorDatabase = Depends(get_db), current_user: dict = Depends(require_permission("departments:read"))):
    repo = DepartmentRepository()
    return await repo.get_multi(db)


@router.post("/", response_model=DepartmentResponse, status_code=status.HTTP_201_CREATED)
async def create_department(data: DepartmentCreate, db: AsyncIOMotorDatabase = Depends(get_db), current_user: dict = Depends(require_permission("departments:write"))):
    repo = DepartmentRepository()
    existing = await repo.get_by_code(db, data.department_code)
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Department code already exists")
    return await repo.create(db, data)


@router.get("/{dept_id}", response_model=DepartmentResponse)
async def get_department(dept_id: str, db: AsyncIOMotorDatabase = Depends(get_db), current_user: dict = Depends(require_permission("departments:read"))):
    repo = DepartmentRepository()
    dept = await repo.get(db, dept_id)
    if not dept:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Department not found")
    return dept


@router.put("/{dept_id}", response_model=DepartmentResponse)
async def update_department(dept_id: str, data: DepartmentUpdate, db: AsyncIOMotorDatabase = Depends(get_db), current_user: dict = Depends(require_permission("departments:write"))):
    repo = DepartmentRepository()
    dept = await repo.update(db, dept_id, data)
    if not dept:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Department not found")
    return dept


@router.delete("/{dept_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_department(dept_id: str, db: AsyncIOMotorDatabase = Depends(get_db), current_user: dict = Depends(require_permission("departments:write"))):
    repo = DepartmentRepository()
    success = await repo.delete(db, dept_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Department not found")
