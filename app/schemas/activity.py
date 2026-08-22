from typing import Optional
from pydantic import BaseModel, ConfigDict
from datetime import datetime

class ActivityCreate(BaseModel):
    city_id: str
    name: str
    category: str
    description: Optional[str] = None
    image_url: Optional[str] = None
    estimated_cost: float = 0.0
    currency: str = "USD"
    estimated_duration_minutes: int = 120
    popularity_score: int = 85

class ActivityResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    city_id: str
    city_name: Optional[str] = None
    country: Optional[str] = None
    name: str
    category: str
    description: Optional[str] = None
    image_url: Optional[str] = None
    estimated_cost: float
    currency: str
    estimated_duration_minutes: int
    popularity_score: int
