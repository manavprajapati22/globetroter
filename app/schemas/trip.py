from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from app.schemas.stop import StopResponse
from app.schemas.budget import BudgetSummaryResponse

class TripCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    description: Optional[str] = None
    cover_photo_url: Optional[str] = None
    start_date: str  # YYYY-MM-DD
    end_date: str    # YYYY-MM-DD
    currency: str = "USD"
    budget_threshold: Optional[float] = None
    daily_budget_limit: Optional[float] = None

class TripUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    cover_photo_url: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    status: Optional[str] = None  # 'planning', 'upcoming', 'ongoing', 'completed'
    visibility: Optional[str] = None  # 'private', 'public'
    currency: Optional[str] = None
    budget_threshold: Optional[float] = None
    daily_budget_limit: Optional[float] = None

class TripSummaryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    owner_id: str
    owner_name: Optional[str] = None
    name: str
    description: Optional[str] = None
    cover_photo_url: Optional[str] = None
    start_date: str
    end_date: str
    status: str
    visibility: str
    currency: str
    stops_count: int = 0
    activities_count: int = 0
    total_estimated_cost: float = 0.0
    destinations: List[str] = []
    is_shared: bool = False
    share_token: Optional[str] = None
    created_at: Optional[datetime] = None

class TripDetailResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    owner_id: str
    owner_name: Optional[str] = None
    name: str
    description: Optional[str] = None
    cover_photo_url: Optional[str] = None
    start_date: str
    end_date: str
    status: str
    visibility: str
    currency: str
    budget_threshold: Optional[float] = None
    daily_budget_limit: Optional[float] = None
    is_shared: bool = False
    share_token: Optional[str] = None
    stops: List[StopResponse] = []
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
