from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.schemas.admin import AdminAnalyticsResponse, AdminUserUpdate
from app.schemas.auth import UserResponse
from app.services.auth_service import get_current_admin
from app.services.admin_service import (
    get_admin_analytics, get_admin_users_list, update_user_status_or_role
)

router = APIRouter(prefix="/api/admin", tags=["Admin Operations"])

@router.get("/analytics/overview", response_model=AdminAnalyticsResponse)
def get_analytics(
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    return get_admin_analytics(db)

@router.get("/users", response_model=List[UserResponse])
def get_users(
    q: Optional[str] = Query(None),
    role: Optional[str] = Query(None),
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    return get_admin_users_list(db, q=q, role=role)

@router.patch("/users/{user_id}", response_model=UserResponse)
def update_user_status(
    user_id: str,
    data: AdminUserUpdate,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    return update_user_status_or_role(db, user_id, data)
