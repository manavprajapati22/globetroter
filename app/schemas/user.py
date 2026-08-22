from typing import Optional
from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from app.schemas.auth import UserResponse

class UserProfileUpdate(BaseModel):
    first_name: Optional[str] = Field(None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(None, min_length=1, max_length=100)
    phone: Optional[str] = None
    city: Optional[str] = None
    country: Optional[str] = None
    additional_information: Optional[str] = None
    profile_photo_url: Optional[str] = None
    language: Optional[str] = None

class ChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str = Field(min_length=6)

class SavedDestinationResponse(BaseModel):
    city_id: str
    city_name: str
    country: str
    region: Optional[str] = None
    image_url: Optional[str] = None
    cost_index: Optional[str] = None
    saved_at: datetime
