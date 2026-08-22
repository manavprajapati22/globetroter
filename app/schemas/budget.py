from typing import Optional, List, Dict
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime

class CostEntryCreate(BaseModel):
    category: str = Field(pattern="^(transport|stay|activities|meals|other)$")
    amount: float = Field(ge=0.0)
    currency: str = "USD"
    date: Optional[str] = None  # YYYY-MM-DD
    description: str = Field(min_length=1, max_length=255)
    stop_id: Optional[str] = None
    itinerary_activity_id: Optional[str] = None
    source: str = "manual"

class CostEntryUpdate(BaseModel):
    category: Optional[str] = Field(None, pattern="^(transport|stay|activities|meals|other)$")
    amount: Optional[float] = Field(None, ge=0.0)
    currency: Optional[str] = None
    date: Optional[str] = None
    description: Optional[str] = None
    stop_id: Optional[str] = None

class CostEntryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    trip_id: str
    stop_id: Optional[str] = None
    itinerary_activity_id: Optional[str] = None
    category: str
    amount: float
    currency: str
    date: Optional[str] = None
    description: str
    source: str
    created_at: Optional[datetime] = None

class DailySpend(BaseModel):
    date: str
    total: float
    breakdown: Dict[str, float]
    is_over_budget: bool = False

class BudgetSummaryResponse(BaseModel):
    trip_id: str
    currency: str
    total_cost: float
    budget_threshold: Optional[float] = None
    daily_budget_limit: Optional[float] = None
    is_over_budget: bool = False
    average_cost_per_day: float
    total_days: int
    category_totals: Dict[str, float]
    category_percentages: Dict[str, float]
    daily_spends: List[DailySpend]
    over_budget_days: List[str]
    costs: List[CostEntryResponse]
