from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.schemas.budget import (
    CostEntryCreate, CostEntryUpdate, CostEntryResponse, BudgetSummaryResponse
)
from app.services.auth_service import get_current_user
from app.services.budget_service import (
    get_trip_budget, add_cost_entry, update_cost_entry, delete_cost_entry
)

router = APIRouter(prefix="/api/trips/{trip_id}", tags=["Budget & Costs"])

@router.get("/budget", response_model=BudgetSummaryResponse)
def get_budget(
    trip_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return get_trip_budget(db, trip_id, user.id)

@router.post("/costs", response_model=CostEntryResponse, status_code=status.HTTP_201_CREATED)
def create_cost(
    trip_id: str,
    data: CostEntryCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return add_cost_entry(db, trip_id, user.id, data)

@router.patch("/costs/{cost_id}", response_model=CostEntryResponse)
def edit_cost(
    trip_id: str,
    cost_id: str,
    data: CostEntryUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_cost_entry(db, trip_id, cost_id, user.id, data)

@router.delete("/costs/{cost_id}")
def remove_cost(
    trip_id: str,
    cost_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return delete_cost_entry(db, trip_id, cost_id, user.id)
