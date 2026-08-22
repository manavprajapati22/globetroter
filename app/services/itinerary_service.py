from datetime import datetime
from typing import List
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.models.trip import Trip, TripStop
from app.models.itinerary import ItineraryActivity
from app.models.activity import Activity
from app.models.cost import CostEntry
from app.services.trip_service import get_trip_or_404
from app.schemas.itinerary import ItineraryActivityCreate, ItineraryActivityUpdate, ItineraryActivityResponse, ActivityReorderRequest

def get_stop_and_verify_owner(db: Session, stop_id: str, user_id: str) -> tuple[TripStop, Trip]:
    stop = db.query(TripStop).filter(TripStop.id == stop_id).first()
    if not stop:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Stop not found")
    trip = get_trip_or_404(db, stop.trip_id, user_id=user_id)
    return stop, trip

def add_activity(db: Session, stop_id: str, user_id: str, data: ItineraryActivityCreate) -> ItineraryActivityResponse:
    stop, trip = get_stop_and_verify_owner(db, stop_id, user_id)
    
    # Validate date
    if data.date < stop.start_date or data.date > stop.end_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Activity date ({data.date}) must fall within stop dates ({stop.start_date} to {stop.end_date})."
        )
        
    title = data.title.strip()
    category = data.category or "Activities"
    desc = data.description
    cost = data.estimated_cost
    
    if data.activity_id:
        catalog_act = db.query(Activity).filter(Activity.id == data.activity_id).first()
        if catalog_act:
            if not data.description and catalog_act.description:
                desc = catalog_act.description
            if data.category == "Activities" and catalog_act.category:
                category = catalog_act.category
            if data.estimated_cost == 0.0 and catalog_act.estimated_cost > 0:
                cost = catalog_act.estimated_cost

    existing_acts = db.query(ItineraryActivity).filter(ItineraryActivity.stop_id == stop.id).count()
    pos = data.position if data.position is not None else existing_acts
    
    act = ItineraryActivity(
        stop_id=stop.id,
        activity_id=data.activity_id,
        title=title,
        description=desc,
        category=category,
        date=data.date,
        start_time=data.start_time,
        end_time=data.end_time,
        estimated_cost=cost,
        currency=data.currency or trip.currency,
        position=pos
    )
    db.add(act)
    db.flush()
    
    # Also create a CostEntry if cost > 0
    if cost > 0:
        cost_entry = CostEntry(
            trip_id=trip.id,
            stop_id=stop.id,
            itinerary_activity_id=act.id,
            category="activities",
            amount=cost,
            currency=data.currency or trip.currency,
            date=data.date,
            description=f"Activity: {title}",
            source="activity"
        )
        db.add(cost_entry)
        
    db.commit()
    db.refresh(act)
    return ItineraryActivityResponse.model_validate(act)

def update_activity(db: Session, activity_id: str, user_id: str, data: ItineraryActivityUpdate) -> ItineraryActivityResponse:
    act = db.query(ItineraryActivity).filter(ItineraryActivity.id == activity_id).first()
    if not act:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Activity not found")
        
    stop, trip = get_stop_and_verify_owner(db, act.stop_id, user_id)
    
    if data.date:
        if data.date < stop.start_date or data.date > stop.end_date:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Activity date ({data.date}) must fall within stop dates ({stop.start_date} to {stop.end_date})."
            )
        act.date = data.date
        
    if data.title is not None:
        act.title = data.title.strip()
    if data.description is not None:
        act.description = data.description
    if data.category is not None:
        act.category = data.category
    if data.start_time is not None:
        act.start_time = data.start_time
    if data.end_time is not None:
        act.end_time = data.end_time
    if data.currency is not None:
        act.currency = data.currency
    if data.position is not None:
        act.position = data.position
        
    if data.estimated_cost is not None:
        act.estimated_cost = data.estimated_cost
        
        # Update or create linked CostEntry
        linked_cost = db.query(CostEntry).filter(CostEntry.itinerary_activity_id == act.id).first()
        if linked_cost:
            linked_cost.amount = data.estimated_cost
            linked_cost.date = act.date
            linked_cost.description = f"Activity: {act.title}"
        elif data.estimated_cost > 0:
            new_cost = CostEntry(
                trip_id=trip.id,
                stop_id=stop.id,
                itinerary_activity_id=act.id,
                category="activities",
                amount=data.estimated_cost,
                currency=act.currency,
                date=act.date,
                description=f"Activity: {act.title}",
                source="activity"
            )
            db.add(new_cost)
            
    db.commit()
    db.refresh(act)
    return ItineraryActivityResponse.model_validate(act)

def delete_activity(db: Session, activity_id: str, user_id: str):
    act = db.query(ItineraryActivity).filter(ItineraryActivity.id == activity_id).first()
    if not act:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Activity not found")
        
    stop, trip = get_stop_and_verify_owner(db, act.stop_id, user_id)
    
    # Delete linked cost entries
    db.query(CostEntry).filter(CostEntry.itinerary_activity_id == act.id).delete()
    
    db.delete(act)
    db.commit()
    
    # Normalize positions
    remaining = db.query(ItineraryActivity).filter(ItineraryActivity.stop_id == stop.id).order_by(ItineraryActivity.position).all()
    for idx, a in enumerate(remaining):
        a.position = idx
    db.commit()
    
    return {"message": "Activity deleted successfully", "id": activity_id}

def reorder_activities(db: Session, stop_id: str, user_id: str, req: ActivityReorderRequest) -> List[ItineraryActivityResponse]:
    stop, trip = get_stop_and_verify_owner(db, stop_id, user_id)
    activities = db.query(ItineraryActivity).filter(ItineraryActivity.stop_id == stop.id).all()
    act_map = {a.id: a for a in activities}
    
    for a_id in req.activity_ids:
        if a_id not in act_map:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Activity {a_id} does not belong to this stop")
            
    for idx, a_id in enumerate(req.activity_ids):
        act_map[a_id].position = idx
        
    db.commit()
    
    updated = db.query(ItineraryActivity).filter(ItineraryActivity.stop_id == stop.id).order_by(ItineraryActivity.position).all()
    return [ItineraryActivityResponse.model_validate(a) for a in updated]
