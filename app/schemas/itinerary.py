from typing import Optional
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime

class ItineraryActivityCreate(BaseModel):
    activity_id: Optional[str] = None
    title: str = Field(min_length=1, max_length=200)
    description: Optional[str] = None
    category: str = "Activities"
    date: str  # YYYY-MM-DD
    start_time: Optional[str] = None  # HH:MM
    end_time: Optional[str] = None    # HH:MM
    estimated_cost: float = 0.0
    currency: str = "USD"
    position: Optional[int] = None

class ItineraryActivityUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    date: Optional[str] = None
    start_time: Optional[str] = None
    end_time: Optional[str] = None
    estimated_cost: Optional[float] = None
    currency: Optional[str] = None
    position: Optional[int] = None

class ItineraryActivityResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    stop_id: str
    activity_id: Optional[str] = None
    title: str
    description: Optional[str] = None
    category: str
    date: str
    start_time: Optional[str] = None
    end_time: Optional[str] = None
    estimated_cost: float
    currency: str
    position: int
    created_at: Optional[datetime] = None

class ActivityReorderRequest(BaseModel):
    activity_ids: list[str]
