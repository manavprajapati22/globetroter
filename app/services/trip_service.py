from datetime import datetime
from typing import Optional, List
from fastapi import HTTPException, status
from sqlalchemy.orm import Session, joinedload
from app.models.trip import Trip, TripStop
from app.models.city import City
from app.models.itinerary import ItineraryActivity
from app.models.cost import CostEntry
from app.models.share import TripShare
from app.models.user import User
from app.schemas.trip import TripCreate, TripUpdate, TripSummaryResponse, TripDetailResponse
from app.schemas.stop import StopResponse
from app.schemas.itinerary import ItineraryActivityResponse
from app.schemas.city import CityResponse

def validate_date_format_and_order(start_date: str, end_date: str):
    try:
        d1 = datetime.strptime(start_date, "%Y-%m-%d")
        d2 = datetime.strptime(end_date, "%Y-%m-%d")
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Dates must be in YYYY-MM-DD format"
        )
    if d2 < d1:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Trip end date must be on or after the start date."
        )

def create_trip(db: Session, user: User, data: TripCreate) -> Trip:
    validate_date_format_and_order(data.start_date, data.end_date)
    
    trip = Trip(
        owner_id=user.id,
        name=data.name.strip(),
        description=data.description.strip() if data.description else None,
        cover_photo_url=data.cover_photo_url,
        start_date=data.start_date,
        end_date=data.end_date,
        status="planning",
        visibility="private",
        currency=data.currency or "USD",
        budget_threshold=data.budget_threshold,
        daily_budget_limit=data.daily_budget_limit
    )
    db.add(trip)
    db.commit()
    db.refresh(trip)
    return trip

def get_user_trips(
    db: Session,
    user_id: str,
    status_filter: Optional[str] = None,
    search: Optional[str] = None
) -> List[TripSummaryResponse]:
    query = db.query(Trip).filter(Trip.owner_id == user_id, Trip.deleted_at.is_(None))
    
    if status_filter and status_filter.lower() != "all":
        query = query.filter(Trip.status == status_filter.lower())
    
    if search:
        search_fmt = f"%{search.lower()}%"
        query = query.filter(Trip.name.ilike(search_fmt) | Trip.description.ilike(search_fmt))
    
    trips = query.order_by(Trip.created_at.desc()).all()
    results = []
    
    for t in trips:
        # Calculate stops, activities, cost, destinations
        stops = db.query(TripStop).filter(TripStop.trip_id == t.id).order_by(TripStop.position).all()
        stops_count = len(stops)
        
        city_ids = [s.city_id for s in stops]
        cities = db.query(City.name).filter(City.id.in_(city_ids)).all() if city_ids else []
        destinations = [c[0] for c in cities]
        
        stop_ids = [s.id for s in stops]
        activities_count = db.query(ItineraryActivity).filter(ItineraryActivity.stop_id.in_(stop_ids)).count() if stop_ids else 0
        
        costs = db.query(CostEntry).filter(CostEntry.trip_id == t.id).all()
        total_cost = sum(c.amount for c in costs)
        
        share = db.query(TripShare).filter(TripShare.trip_id == t.id, TripShare.is_active == True).first()
        
        results.append(TripSummaryResponse(
            id=t.id,
            owner_id=t.owner_id,
            owner_name=f"{t.owner.first_name} {t.owner.last_name}" if t.owner else None,
            name=t.name,
            description=t.description,
            cover_photo_url=t.cover_photo_url,
            start_date=t.start_date,
            end_date=t.end_date,
            status=t.status,
            visibility=t.visibility,
            currency=t.currency,
            stops_count=stops_count,
            activities_count=activities_count,
            total_estimated_cost=round(total_cost, 2),
            destinations=destinations,
            is_shared=bool(share and share.is_active),
            share_token=share.share_token if share else None,
            created_at=t.created_at
        ))
        
    return results

def get_trip_or_404(db: Session, trip_id: str, user_id: Optional[str] = None, allow_admin: bool = True) -> Trip:
    query = db.query(Trip).filter(Trip.id == trip_id, Trip.deleted_at.is_(None))
    trip = query.first()
    if not trip:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Trip not found"
        )
    if user_id:
        user = db.query(User).filter(User.id == user_id).first()
        is_admin = user and user.role == "admin" and allow_admin
        if trip.owner_id != user_id and not is_admin:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to access this trip."
            )
    return trip

def get_trip_detail(db: Session, trip_id: str, user_id: str) -> TripDetailResponse:
    trip = get_trip_or_404(db, trip_id, user_id=user_id)
    
    stops_db = db.query(TripStop).filter(TripStop.trip_id == trip.id).order_by(TripStop.position).all()
    stops_response = []
    
    for s in stops_db:
        city_res = CityResponse.model_validate(s.city) if s.city else None
        acts = db.query(ItineraryActivity).filter(ItineraryActivity.stop_id == s.id).order_by(ItineraryActivity.position, ItineraryActivity.date, ItineraryActivity.start_time).all()
        acts_res = [ItineraryActivityResponse.model_validate(a) for a in acts]
        
        stops_response.append(StopResponse(
            id=s.id,
            trip_id=s.trip_id,
            city_id=s.city_id,
            city=city_res,
            start_date=s.start_date,
            end_date=s.end_date,
            position=s.position,
            notes=s.notes,
            activities=acts_res
        ))
        
    share = db.query(TripShare).filter(TripShare.trip_id == trip.id, TripShare.is_active == True).first()
    
    return TripDetailResponse(
        id=trip.id,
        owner_id=trip.owner_id,
        owner_name=f"{trip.owner.first_name} {trip.owner.last_name}" if trip.owner else None,
        name=trip.name,
        description=trip.description,
        cover_photo_url=trip.cover_photo_url,
        start_date=trip.start_date,
        end_date=trip.end_date,
        status=trip.status,
        visibility=trip.visibility,
        currency=trip.currency,
        budget_threshold=trip.budget_threshold,
        daily_budget_limit=trip.daily_budget_limit,
        is_shared=bool(share and share.is_active),
        share_token=share.share_token if share else None,
        stops=stops_response,
        created_at=trip.created_at,
        updated_at=trip.updated_at
    )

def update_trip(db: Session, trip_id: str, user_id: str, data: TripUpdate) -> Trip:
    trip = get_trip_or_404(db, trip_id, user_id=user_id)
    
    new_start = data.start_date or trip.start_date
    new_end = data.end_date or trip.end_date
    
    if data.start_date or data.end_date:
        validate_date_format_and_order(new_start, new_end)
        # Check if existing stops exceed new boundaries
        stops = db.query(TripStop).filter(TripStop.trip_id == trip.id).all()
        for s in stops:
            if s.start_date < new_start or s.end_date > new_end:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Cannot resize trip dates to ({new_start} - {new_end}) because Stop in '{s.city.name if s.city else 'stop'}' is scheduled for ({s.start_date} - {s.end_date}). Adjust stop dates first."
                )
        trip.start_date = new_start
        trip.end_date = new_end
        
    if data.name is not None:
        trip.name = data.name.strip()
    if data.description is not None:
        trip.description = data.description.strip() if data.description else None
    if data.cover_photo_url is not None:
        trip.cover_photo_url = data.cover_photo_url
    if data.status is not None:
        trip.status = data.status
    if data.visibility is not None:
        trip.visibility = data.visibility
    if data.currency is not None:
        trip.currency = data.currency
    if data.budget_threshold is not None:
        trip.budget_threshold = data.budget_threshold
    if data.daily_budget_limit is not None:
        trip.daily_budget_limit = data.daily_budget_limit
        
    db.commit()
    db.refresh(trip)
    return trip

def delete_trip(db: Session, trip_id: str, user_id: str):
    trip = get_trip_or_404(db, trip_id, user_id=user_id)
    db.delete(trip)
    db.commit()
    return {"message": "Trip successfully deleted", "trip_id": trip_id}
