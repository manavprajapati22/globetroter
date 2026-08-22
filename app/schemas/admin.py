from typing import Optional, List, Dict
from pydantic import BaseModel
from datetime import datetime
from app.schemas.auth import UserResponse

class AnalyticsKPIMetrics(BaseModel):
    total_users: int
    total_trips: int
    total_stops: int
    total_activities: int
    total_shared_trips: int
    total_planned_budget: float

class CityRanking(BaseModel):
    city_id: str
    name: str
    country: str
    image_url: Optional[str] = None
    trip_count: int
    saved_count: int

class ActivityRanking(BaseModel):
    activity_id: str
    name: str
    category: str
    city_name: str
    country: str
    usage_count: int

class CategoryBreakdown(BaseModel):
    category: str
    count: int
    percentage: float

class AdminAnalyticsResponse(BaseModel):
    kpis: AnalyticsKPIMetrics
    top_cities: List[CityRanking]
    top_activities: List[ActivityRanking]
    category_breakdown: List[CategoryBreakdown]
    monthly_trips: List[Dict[str, int | str]]

class AdminUserUpdate(BaseModel):
    role: Optional[str] = None  # 'user', 'admin'
    status: Optional[str] = None  # 'active', 'suspended'
