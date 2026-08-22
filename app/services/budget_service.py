from datetime import datetime, timedelta
from typing import List, Dict
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.models.trip import Trip, TripStop
from app.models.cost import CostEntry
from app.services.trip_service import get_trip_or_404
from app.schemas.budget import (
    CostEntryCreate, CostEntryUpdate, CostEntryResponse,
    BudgetSummaryResponse, DailySpend
)

def get_trip_dates_list(start_date: str, end_date: str) -> List[str]:
    d1 = datetime.strptime(start_date, "%Y-%m-%d")
    d2 = datetime.strptime(end_date, "%Y-%m-%d")
    days_count = (d2 - d1).days + 1
    return [(d1 + timedelta(days=i)).strftime("%Y-%m-%d") for i in range(max(1, days_count))]

def get_trip_budget(db: Session, trip_id: str, user_id: str) -> BudgetSummaryResponse:
    trip = get_trip_or_404(db, trip_id, user_id=user_id)
    costs = db.query(CostEntry).filter(CostEntry.trip_id == trip.id).order_by(CostEntry.date, CostEntry.created_at).all()
    
    total_cost = sum(c.amount for c in costs)
    
    # Calculate categories
    categories = ["transport", "stay", "activities", "meals", "other"]
    category_totals = {cat: 0.0 for cat in categories}
    
    for c in costs:
        cat = c.category.lower() if c.category else "other"
        if cat in category_totals:
            category_totals[cat] += c.amount
        else:
            category_totals["other"] += c.amount
            
    category_percentages = {}
    for cat, amt in category_totals.items():
        category_percentages[cat] = round((amt / total_cost * 100), 1) if total_cost > 0 else 0.0
        category_totals[cat] = round(amt, 2)
        
    dates = get_trip_dates_list(trip.start_date, trip.end_date)
    total_days = len(dates)
    avg_per_day = round(total_cost / total_days, 2) if total_days > 0 else round(total_cost, 2)
    
    # Calculate daily spends
    daily_map: Dict[str, Dict[str, float]] = {d: {cat: 0.0 for cat in categories} for d in dates}
    for c in costs:
        if c.date and c.date in daily_map:
            cat = c.category.lower() if c.category else "other"
            if cat in daily_map[c.date]:
                daily_map[c.date][cat] += c.amount
            else:
                daily_map[c.date]["other"] += c.amount
                
    daily_spends = []
    over_budget_days = []
    
    for d in dates:
        b_down = daily_map[d]
        d_total = sum(b_down.values())
        is_day_over = False
        if trip.daily_budget_limit and d_total > trip.daily_budget_limit:
            is_day_over = True
            over_budget_days.append(d)
            
        daily_spends.append(DailySpend(
            date=d,
            total=round(d_total, 2),
            breakdown={k: round(v, 2) for k, v in b_down.items()},
            is_over_budget=is_day_over
        ))
        
    is_trip_over_budget = bool(
        (trip.budget_threshold and total_cost > trip.budget_threshold) or
        len(over_budget_days) > 0
    )
    
    cost_responses = [CostEntryResponse.model_validate(c) for c in costs]
    
    return BudgetSummaryResponse(
        trip_id=trip.id,
        currency=trip.currency,
        total_cost=round(total_cost, 2),
        budget_threshold=trip.budget_threshold,
        daily_budget_limit=trip.daily_budget_limit,
        is_over_budget=is_trip_over_budget,
        average_cost_per_day=avg_per_day,
        total_days=total_days,
        category_totals=category_totals,
        category_percentages=category_percentages,
        daily_spends=daily_spends,
        over_budget_days=over_budget_days,
        costs=cost_responses
    )

def add_cost_entry(db: Session, trip_id: str, user_id: str, data: CostEntryCreate) -> CostEntryResponse:
    trip = get_trip_or_404(db, trip_id, user_id=user_id)
    
    if data.stop_id:
        stop = db.query(TripStop).filter(TripStop.id == data.stop_id, TripStop.trip_id == trip.id).first()
        if not stop:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Stop not found on this trip")
            
    cost = CostEntry(
        trip_id=trip.id,
        stop_id=data.stop_id,
        itinerary_activity_id=data.itinerary_activity_id,
        category=data.category.lower(),
        amount=data.amount,
        currency=data.currency or trip.currency,
        date=data.date,
        description=data.description.strip(),
        source=data.source or "manual"
    )
    db.add(cost)
    db.commit()
    db.refresh(cost)
    return CostEntryResponse.model_validate(cost)

def update_cost_entry(db: Session, trip_id: str, cost_id: str, user_id: str, data: CostEntryUpdate) -> CostEntryResponse:
    trip = get_trip_or_404(db, trip_id, user_id=user_id)
    cost = db.query(CostEntry).filter(CostEntry.id == cost_id, CostEntry.trip_id == trip.id).first()
    if not cost:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cost entry not found")
        
    if data.category is not None:
        cost.category = data.category.lower()
    if data.amount is not None:
        cost.amount = data.amount
    if data.currency is not None:
        cost.currency = data.currency
    if data.date is not None:
        cost.date = data.date
    if data.description is not None:
        cost.description = data.description.strip()
    if data.stop_id is not None:
        cost.stop_id = data.stop_id
        
    db.commit()
    db.refresh(cost)
    return CostEntryResponse.model_validate(cost)

def delete_cost_entry(db: Session, trip_id: str, cost_id: str, user_id: str):
    trip = get_trip_or_404(db, trip_id, user_id=user_id)
    cost = db.query(CostEntry).filter(CostEntry.id == cost_id, CostEntry.trip_id == trip.id).first()
    if not cost:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cost entry not found")
        
    db.delete(cost)
    db.commit()
    return {"message": "Cost entry deleted successfully", "id": cost_id}
