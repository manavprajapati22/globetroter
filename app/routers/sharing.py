from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.schemas.share import ShareResponse, PublicTripResponse, CopyTripResponse
from app.services.auth_service import get_current_user
from app.services.share_service import (
    create_or_get_share, revoke_share, get_public_itinerary, copy_public_trip
)

router = APIRouter(tags=["Sharing & Public"])

@router.post("/api/trips/{trip_id}/share", response_model=ShareResponse)
def share_trip(
    trip_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_or_get_share(db, trip_id, user.id)

@router.delete("/api/trips/{trip_id}/share")
def unshare_trip(
    trip_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return revoke_share(db, trip_id, user.id)

@router.get("/api/public/itineraries/{share_token}", response_model=PublicTripResponse)
def view_public_itinerary(
    share_token: str,
    db: Session = Depends(get_db)
):
    return get_public_itinerary(db, share_token)

@router.post("/api/public/itineraries/{share_token}/copy", response_model=CopyTripResponse, status_code=status.HTTP_201_CREATED)
def copy_itinerary(
    share_token: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return copy_public_trip(db, share_token, user)
