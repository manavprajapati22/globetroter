from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.schemas.itinerary import (
    ItineraryActivityCreate, ItineraryActivityUpdate,
    ItineraryActivityResponse, ActivityReorderRequest
)
from app.services.auth_service import get_current_user
from app.services.itinerary_service import (
    add_activity, update_activity, delete_activity, reorder_activities
)

router = APIRouter(tags=["Itinerary Activities"])

@router.post("/api/stops/{stop_id}/activities", response_model=ItineraryActivityResponse, status_code=status.HTTP_201_CREATED)
def create_stop_activity(
    stop_id: str,
    data: ItineraryActivityCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return add_activity(db, stop_id, user.id, data)

@router.patch("/api/itinerary-activities/{activity_id}", response_model=ItineraryActivityResponse)
def edit_itinerary_activity(
    activity_id: str,
    data: ItineraryActivityUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_activity(db, activity_id, user.id, data)

@router.delete("/api/itinerary-activities/{activity_id}")
def remove_itinerary_activity(
    activity_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return delete_activity(db, activity_id, user.id)

@router.post("/api/stops/{stop_id}/activities/reorder", response_model=List[ItineraryActivityResponse])
def reorder_stop_activities(
    stop_id: str,
    req: ActivityReorderRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return reorder_activities(db, stop_id, user.id, req)
