from datetime import datetime, timezone
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.schemas.auth import UserResponse
from app.schemas.user import UserProfileUpdate, SavedDestinationResponse
from app.services.auth_service import get_current_user
from app.services.discovery_service import get_user_saved_destinations, toggle_save_destination

router = APIRouter(prefix="/api/me", tags=["User Profile"])

@router.get("", response_model=UserResponse)
def get_profile(user: User = Depends(get_current_user)):
    return UserResponse.model_validate(user)

@router.patch("", response_model=UserResponse)
def update_profile(
    data: UserProfileUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if data.first_name is not None:
        user.first_name = data.first_name.strip()
    if data.last_name is not None:
        user.last_name = data.last_name.strip()
    if data.phone is not None:
        user.phone = data.phone.strip() if data.phone else None
    if data.city is not None:
        user.city = data.city.strip() if data.city else None
    if data.country is not None:
        user.country = data.country.strip() if data.country else None
    if data.additional_information is not None:
        user.additional_information = data.additional_information.strip() if data.additional_information else None
    if data.profile_photo_url is not None:
        user.profile_photo_url = data.profile_photo_url
    if data.language is not None:
        user.language = data.language
        
    db.commit()
    db.refresh(user)
    return UserResponse.model_validate(user)

@router.delete("")
def delete_account(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    user.deleted_at = datetime.now(timezone.utc)
    user.status = "deleted"
    db.commit()
    return {"message": "Account successfully scheduled for deletion and session invalidated"}

@router.get("/saved-destinations", response_model=List[SavedDestinationResponse])
def list_saved_destinations(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return get_user_saved_destinations(db, user.id)

@router.post("/saved-destinations/{city_id}")
def save_destination(
    city_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return toggle_save_destination(db, user.id, city_id)

@router.delete("/saved-destinations/{city_id}")
def remove_saved_destination(
    city_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return toggle_save_destination(db, user.id, city_id)
