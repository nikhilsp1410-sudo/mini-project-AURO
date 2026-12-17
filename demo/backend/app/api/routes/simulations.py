from fastapi import APIRouter, Depends, HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.db.database import get_db
from app.db.repositories import SimulationRepository
from app.services.simulation_service import SimulationService
from app.api.deps import get_current_user, require_permission
from app.schemas import SimulationCreate, SimulationResponse

router = APIRouter()


@router.post("/", response_model=SimulationResponse, status_code=status.HTTP_201_CREATED)
async def create_simulation(data: SimulationCreate, db: AsyncIOMotorDatabase = Depends(get_db), current_user: dict = Depends(require_permission("simulations:write"))):
    service = SimulationService(db)
    sim = await service.create_simulation(
        base_version_id=data.base_schedule_version_id,
        trigger_unavailability_id=data.trigger_unavailability_id,
        created_by=current_user["user_id"],
    )
    return sim


@router.get("/", response_model=list[SimulationResponse])
async def list_simulations(db: AsyncIOMotorDatabase = Depends(get_db), current_user: dict = Depends(require_permission("simulations:read"))):
    repo = SimulationRepository()
    return await repo.get_multi(db)


@router.get("/{sim_id}", response_model=SimulationResponse)
async def get_simulation(sim_id: str, db: AsyncIOMotorDatabase = Depends(get_db), current_user: dict = Depends(require_permission("simulations:read"))):
    repo = SimulationRepository()
    sim = await repo.get(db, sim_id)
    if not sim:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Simulation not found")
    return sim
