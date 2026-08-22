from typing import Optional, List
from pydantic import BaseModel, ConfigDict
from datetime import datetime
from app.schemas.city import CityResponse
from app.schemas.itinerary import ItineraryActivityResponse

class StopCreate(BaseModel):
    city_id: str
    start_date: str  # YYYY-MM-DD
    end_date: str    # YYYY-MM-DD
    position: Optional[int] = None
    notes: Optional[str] = None

class StopUpdate(BaseModel):
    city_id: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    position: Optional[int] = None
    notes: Optional[str] = None

class StopResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    trip_id: str
    city_id: str
    city: Optional[CityResponse] = None
    start_date: str
    end_date: str
    position: int
    notes: Optional[str] = None
    activities: List[ItineraryActivityResponse] = []

class StopReorderRequest(BaseModel):
    stop_ids: List[str]
