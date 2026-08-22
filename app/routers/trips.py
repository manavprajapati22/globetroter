from typing import List, Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.schemas.trip import (
    TripCreate, TripUpdate, TripSummaryResponse, TripDetailResponse
)
from app.schemas.stop import (
    StopCreate, StopUpdate, StopResponse, StopReorderRequest
)
from app.services.auth_service import get_current_user
from app.services.trip_service import (
    create_trip, get_user_trips, get_trip_detail, update_trip, delete_trip
)
from app.services.stop_service import (
    add_stop, update_stop, delete_stop, reorder_stops
)

router = APIRouter(prefix="/api/trips", tags=["Trips & Stops"])

@router.get("", response_model=List[TripSummaryResponse])
def list_trips(
    status: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return get_user_trips(db, user.id, status_filter=status, search=search)

@router.post("", response_model=TripSummaryResponse, status_code=status.HTTP_201_CREATED)
def create_new_trip(
    data: TripCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    trip = create_trip(db, user, data)
    return TripSummaryResponse(
        id=trip.id,
        owner_id=trip.owner_id,
        owner_name=f"{user.first_name} {user.last_name}",
        name=trip.name,
        description=trip.description,
        cover_photo_url=trip.cover_photo_url,
        start_date=trip.start_date,
        end_date=trip.end_date,
        status=trip.status,
        visibility=trip.visibility,
        currency=trip.currency,
        stops_count=0,
        activities_count=0,
        total_estimated_cost=0.0,
        destinations=[],
        is_shared=False,
        share_token=None,
        created_at=trip.created_at
    )

@router.get("/{trip_id}", response_model=TripDetailResponse)
def get_single_trip(
    trip_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return get_trip_detail(db, trip_id, user.id)

@router.patch("/{trip_id}", response_model=TripDetailResponse)
def update_single_trip(
    trip_id: str,
    data: TripUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    update_trip(db, trip_id, user.id, data)
    return get_trip_detail(db, trip_id, user.id)

@router.delete("/{trip_id}")
def delete_single_trip(
    trip_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return delete_trip(db, trip_id, user.id)

# --- Stops Sub-resource ---

@router.post("/{trip_id}/stops", response_model=StopResponse, status_code=status.HTTP_201_CREATED)
def add_stop_to_trip(
    trip_id: str,
    data: StopCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return add_stop(db, trip_id, user.id, data)

@router.patch("/{trip_id}/stops/{stop_id}", response_model=StopResponse)
def edit_stop(
    trip_id: str,
    stop_id: str,
    data: StopUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_stop(db, trip_id, stop_id, user.id, data)

@router.delete("/{trip_id}/stops/{stop_id}")
def remove_stop(
    trip_id: str,
    stop_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return delete_stop(db, trip_id, stop_id, user.id)

@router.post("/{trip_id}/stops/reorder", response_model=List[StopResponse])
def reorder_trip_stops(
    trip_id: str,
    req: StopReorderRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return reorder_stops(db, trip_id, user.id, req)
