from typing import Optional, List
from pydantic import BaseModel, ConfigDict
from datetime import datetime

class CityCreate(BaseModel):
    name: str
    country: str
    state: Optional[str] = None
    region: Optional[str] = None
    cost_index: str = "₹₹"
    popularity_score: int = 80
    rating: Optional[float] = 4.5
    best_time: Optional[str] = None
    average_budget: Optional[str] = None
    category: Optional[str] = None
    image_url: Optional[str] = None
    description: Optional[str] = None

class CityResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    country: str
    state: Optional[str] = None
    region: Optional[str] = None
    cost_index: str
    popularity_score: int
    rating: Optional[float] = 4.5
    best_time: Optional[str] = None
    average_budget: Optional[str] = None
    category: Optional[str] = None
    image_url: Optional[str] = None
    description: Optional[str] = None
    is_saved: Optional[bool] = False
