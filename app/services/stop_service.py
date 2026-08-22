from datetime import datetime
from typing import List
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.models.trip import Trip, TripStop
from app.models.city import City
from app.models.itinerary import ItineraryActivity
from app.models.cost import CostEntry
from app.services.trip_service import get_trip_or_404, validate_date_format_and_order
from app.schemas.stop import StopCreate, StopUpdate, StopResponse, StopReorderRequest
from app.schemas.city import CityResponse
from app.schemas.itinerary import ItineraryActivityResponse

def validate_stop_dates_within_trip(stop_start: str, stop_end: str, trip: Trip):
    validate_date_format_and_order(stop_start, stop_end)
    if stop_start < trip.start_date or stop_end > trip.end_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Stop dates ({stop_start} to {stop_end}) must fall within the trip's date range ({trip.start_date} to {trip.end_date})."
        )

def add_stop(db: Session, trip_id: str, user_id: str, data: StopCreate) -> StopResponse:
    trip = get_trip_or_404(db, trip_id, user_id=user_id)
    validate_stop_dates_within_trip(data.start_date, data.end_date, trip)
    
    city = db.query(City).filter(City.id == data.city_id).first()
    if not city:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Specified city does not exist."
        )
        
    existing_stops = db.query(TripStop).filter(TripStop.trip_id == trip.id).order_by(TripStop.position).all()
    
    if data.position is not None:
        pos = data.position
    else:
        pos = len(existing_stops)
        
    stop = TripStop(
        trip_id=trip.id,
        city_id=city.id,
        start_date=data.start_date,
        end_date=data.end_date,
        position=pos,
        notes=data.notes
    )
    db.add(stop)
    db.commit()
    db.refresh(stop)
    
    return StopResponse(
        id=stop.id,
        trip_id=stop.trip_id,
        city_id=stop.city_id,
        city=CityResponse.model_validate(city),
        start_date=stop.start_date,
        end_date=stop.end_date,
        position=stop.position,
        notes=stop.notes,
        activities=[]
    )

def update_stop(db: Session, trip_id: str, stop_id: str, user_id: str, data: StopUpdate) -> StopResponse:
    trip = get_trip_or_404(db, trip_id, user_id=user_id)
    stop = db.query(TripStop).filter(TripStop.id == stop_id, TripStop.trip_id == trip.id).first()
    if not stop:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Stop not found on this trip."
        )
        
    new_start = data.start_date or stop.start_date
    new_end = data.end_date or stop.end_date
    
    if data.start_date or data.end_date:
        validate_stop_dates_within_trip(new_start, new_end, trip)
        # Check existing activities on this stop
        activities = db.query(ItineraryActivity).filter(ItineraryActivity.stop_id == stop.id).all()
        for act in activities:
            if act.date < new_start or act.date > new_end:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Cannot change stop dates to ({new_start} - {new_end}) because activity '{act.title}' is on {act.date}. Reschedule or delete that activity first."
                )
        stop.start_date = new_start
        stop.end_date = new_end
        
    if data.city_id:
        city = db.query(City).filter(City.id == data.city_id).first()
        if not city:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="City not found")
        stop.city_id = city.id
        
    if data.notes is not None:
        stop.notes = data.notes
        
    db.commit()
    db.refresh(stop)
    
    acts = db.query(ItineraryActivity).filter(ItineraryActivity.stop_id == stop.id).order_by(ItineraryActivity.position).all()
    return StopResponse(
        id=stop.id,
        trip_id=stop.trip_id,
        city_id=stop.city_id,
        city=CityResponse.model_validate(stop.city) if stop.city else None,
        start_date=stop.start_date,
        end_date=stop.end_date,
        position=stop.position,
        notes=stop.notes,
        activities=[ItineraryActivityResponse.model_validate(a) for a in acts]
    )

def delete_stop(db: Session, trip_id: str, stop_id: str, user_id: str):
    trip = get_trip_or_404(db, trip_id, user_id=user_id)
    stop = db.query(TripStop).filter(TripStop.id == stop_id, TripStop.trip_id == trip.id).first()
    if not stop:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Stop not found on this trip."
        )
        
    db.delete(stop)
    db.commit()
    
    # Re-normalize positions of remaining stops
    remaining = db.query(TripStop).filter(TripStop.trip_id == trip.id).order_by(TripStop.position).all()
    for idx, s in enumerate(remaining):
        s.position = idx
    db.commit()
    
    return {"message": "Stop successfully removed", "stop_id": stop_id}

def reorder_stops(db: Session, trip_id: str, user_id: str, req: StopReorderRequest) -> List[StopResponse]:
    trip = get_trip_or_404(db, trip_id, user_id=user_id)
    stops = db.query(TripStop).filter(TripStop.trip_id == trip.id).all()
    stop_map = {s.id: s for s in stops}
    
    for s_id in req.stop_ids:
        if s_id not in stop_map:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Stop {s_id} does not belong to this trip"
            )
            
    # Step 1: Assign temporary negative positions to prevent unique constraint conflicts
    for idx, s in enumerate(stops):
        s.position = -(idx + 1000)
    db.flush()
    
    # Step 2: Assign desired sequential positions
    for idx, s_id in enumerate(req.stop_ids):
        stop_map[s_id].position = idx
        
    db.commit()
    
    updated_stops = db.query(TripStop).filter(TripStop.trip_id == trip.id).order_by(TripStop.position).all()
    result = []
    for s in updated_stops:
        acts = db.query(ItineraryActivity).filter(ItineraryActivity.stop_id == s.id).order_by(ItineraryActivity.position).all()
        result.append(StopResponse(
            id=s.id,
            trip_id=s.trip_id,
            city_id=s.city_id,
            city=CityResponse.model_validate(s.city) if s.city else None,
            start_date=s.start_date,
            end_date=s.end_date,
            position=s.position,
            notes=s.notes,
            activities=[ItineraryActivityResponse.model_validate(a) for a in acts]
        ))
    return result
