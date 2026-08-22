from typing import Optional, List, Dict
from pydantic import BaseModel
from datetime import datetime
from app.schemas.stop import StopResponse
from app.schemas.budget import BudgetSummaryResponse

class ShareResponse(BaseModel):
    trip_id: str
    share_token: str
    share_url: str
    is_active: bool
    created_at: datetime

class PublicTripStopResponse(BaseModel):
    id: str
    city_name: str
    country: str
    region: Optional[str] = None
    city_image_url: Optional[str] = None
    start_date: str
    end_date: str
    position: int
    notes: Optional[str] = None
    activities: List[Dict] = []

class PublicTripResponse(BaseModel):
    share_token: str
    name: str
    description: Optional[str] = None
    cover_photo_url: Optional[str] = None
    start_date: str
    end_date: str
    currency: str
    owner_name: str
    total_days: int
    stops_count: int
    activities_count: int
    destinations: List[str]
    stops: List[PublicTripStopResponse]
    budget_summary: Optional[Dict] = None
    created_at: datetime

class CopyTripResponse(BaseModel):
    message: str
    new_trip_id: str
    trip_name: str
