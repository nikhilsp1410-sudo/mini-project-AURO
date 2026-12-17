from fastapi import APIRouter, Depends, HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.db.database import get_db
from app.db.repositories import CourseRepository
from app.schemas import CourseCreate, CourseUpdate, CourseResponse
from app.api.deps import get_current_user, require_permission

router = APIRouter()


@router.get("/", response_model=list[CourseResponse])
async def list_courses(db: AsyncIOMotorDatabase = Depends(get_db), current_user: dict = Depends(require_permission("courses:read"))):
    repo = CourseRepository()
    return await repo.get_multi(db)


@router.post("/", response_model=CourseResponse, status_code=status.HTTP_201_CREATED)
async def create_course(data: CourseCreate, db: AsyncIOMotorDatabase = Depends(get_db), current_user: dict = Depends(require_permission("courses:write"))):
    repo = CourseRepository()
    return await repo.create(db, data)


@router.get("/{course_id}", response_model=CourseResponse)
async def get_course(course_id: str, db: AsyncIOMotorDatabase = Depends(get_db), current_user: dict = Depends(require_permission("courses:read"))):
    repo = CourseRepository()
    course = await repo.get(db, course_id)
    if not course:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found")
    return course


@router.put("/{course_id}", response_model=CourseResponse)
async def update_course(course_id: str, data: CourseUpdate, db: AsyncIOMotorDatabase = Depends(get_db), current_user: dict = Depends(require_permission("courses:write"))):
    repo = CourseRepository()
    course = await repo.update(db, course_id, data)
    if not course:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found")
    return course


@router.delete("/{course_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_course(course_id: str, db: AsyncIOMotorDatabase = Depends(get_db), current_user: dict = Depends(require_permission("courses:write"))):
    repo = CourseRepository()
    success = await repo.delete(db, course_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found")
