from fastapi import APIRouter, Depends, HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.db.database import get_db
from app.core.security import verify_password, get_password_hash, create_access_token
from app.schemas import LoginRequest, Token, UserCreate, UserResponse
from app.db.repositories import UserRepository
from app.api.deps import get_current_user, oauth2_scheme, user_repo

router = APIRouter()


@router.post("/login", response_model=Token)
async def login(request: LoginRequest, db: AsyncIOMotorDatabase = Depends(get_db)):
    user = await user_repo.get_by_email(db, request.email)
    if not user or not verify_password(request.password, user["password_hash"]):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect email or password")
    access_token = create_access_token(data={"sub": user["email"], "role": user["role"], "user_id": str(user["user_id"])})
    return {"access_token": access_token, "token_type": "bearer"}


@router.post("/register", response_model=UserResponse)
async def register(request: UserCreate, db: AsyncIOMotorDatabase = Depends(get_db)):
    existing = await user_repo.get_by_email(db, request.email)
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")
    user_data = {
        "full_name": request.full_name,
        "email": request.email,
        "password_hash": get_password_hash(request.password),
        "role": request.role,
        "department_id": str(request.department_id) if request.department_id else None,
        "is_active": request.is_active,
    }
    user = await user_repo.create(db, user_data)
    return user


@router.get("/me", response_model=UserResponse)
async def me(current_user: dict = Depends(get_current_user)):
    return current_user
