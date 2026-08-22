from typing import Optional, List
from pydantic import BaseModel, ConfigDict
from datetime import datetime

class CityCreate(BaseModel):
    name: str
    country: str
    region: Optional[str] = None
    cost_index: str = "$$"
    popularity_score: int = 80
    image_url: Optional[str] = None
    description: Optional[str] = None

class CityResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    country: str
    region: Optional[str] = None
    cost_index: str
    popularity_score: int
    image_url: Optional[str] = None
    description: Optional[str] = None
    is_saved: Optional[bool] = False
