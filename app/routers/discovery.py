from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.schemas.city import CityResponse
from app.schemas.activity import ActivityResponse
from app.services.auth_service import get_current_user_optional
from app.services.discovery_service import get_cities, get_city_by_id, get_activities

router = APIRouter(tags=["Discovery"])

@router.get("/api/cities", response_model=List[CityResponse])
def list_cities(
    q: Optional[str] = Query(None),
    country: Optional[str] = Query(None),
    state: Optional[str] = Query(None),
    region: Optional[str] = Query(None),
    cost_index: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    min_rating: Optional[float] = Query(None),
    sort_by: Optional[str] = Query("popularity_desc"),
    user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db)
):
    user_id = user.id if user else None
    return get_cities(
        db,
        q=q,
        country=country,
        state=state,
        region=region,
        cost_index=cost_index,
        category=category,
        min_rating=min_rating,
        sort_by=sort_by,
        current_user_id=user_id
    )

@router.get("/api/cities/{city_id}", response_model=CityResponse)
def get_city(
    city_id: str,
    user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db)
):
    user_id = user.id if user else None
    return get_city_by_id(db, city_id, current_user_id=user_id)

@router.get("/api/activities", response_model=List[ActivityResponse])
def list_activities(
    q: Optional[str] = Query(None),
    cityId: Optional[str] = Query(None),
    type: Optional[str] = Query(None),
    minCost: Optional[float] = Query(None),
    maxCost: Optional[float] = Query(None),
    duration: Optional[int] = Query(None),
    db: Session = Depends(get_db)
):
    return get_activities(
        db,
        q=q,
        city_id=cityId,
        category=type,
        min_cost=minCost,
        max_cost=maxCost,
        max_duration=duration
    )
