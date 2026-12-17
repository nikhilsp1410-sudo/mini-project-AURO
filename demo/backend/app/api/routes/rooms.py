from fastapi import APIRouter, Depends, HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.db.database import get_db
from app.db.repositories import RoomRepository
from app.schemas import RoomCreate, RoomUpdate, RoomResponse
from app.api.deps import get_current_user, require_permission

router = APIRouter()


@router.get("/", response_model=list[RoomResponse])
async def list_rooms(db: AsyncIOMotorDatabase = Depends(get_db), current_user: dict = Depends(require_permission("rooms:read"))):
    repo = RoomRepository()
    return await repo.get_multi(db)


@router.post("/", response_model=RoomResponse, status_code=status.HTTP_201_CREATED)
async def create_room(data: RoomCreate, db: AsyncIOMotorDatabase = Depends(get_db), current_user: dict = Depends(require_permission("rooms:write"))):
    repo = RoomRepository()
    return await repo.create(db, data)


@router.get("/{room_id}", response_model=RoomResponse)
async def get_room(room_id: str, db: AsyncIOMotorDatabase = Depends(get_db), current_user: dict = Depends(require_permission("rooms:read"))):
    repo = RoomRepository()
    room = await repo.get(db, room_id)
    if not room:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Room not found")
    return room


@router.put("/{room_id}", response_model=RoomResponse)
async def update_room(room_id: str, data: RoomUpdate, db: AsyncIOMotorDatabase = Depends(get_db), current_user: dict = Depends(require_permission("rooms:write"))):
    repo = RoomRepository()
    room = await repo.update(db, room_id, data)
    if not room:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Room not found")
    return room


@router.delete("/{room_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_room(room_id: str, db: AsyncIOMotorDatabase = Depends(get_db), current_user: dict = Depends(require_permission("rooms:write"))):
    repo = RoomRepository()
    success = await repo.delete(db, room_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Room not found")
