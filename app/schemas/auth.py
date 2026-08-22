from typing import Optional
from pydantic import BaseModel, EmailStr, Field, ConfigDict
from datetime import datetime

class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    phone: Optional[str] = None
    city: Optional[str] = None
    country: Optional[str] = None
    additional_information: Optional[str] = None
    profile_photo_url: Optional[str] = None

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class ForgotPasswordRequest(BaseModel):
    email: EmailStr

class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str = Field(min_length=6)

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: "UserResponse"

class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    email: str
    first_name: str
    last_name: str
    phone: Optional[str] = None
    city: Optional[str] = None
    country: Optional[str] = None
    additional_information: Optional[str] = None
    profile_photo_url: Optional[str] = None
    language: str = "en"
    role: str = "user"
    status: str = "active"
    created_at: Optional[datetime] = None

TokenResponse.model_rebuild()
