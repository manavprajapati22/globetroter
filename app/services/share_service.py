from datetime import datetime, timezone
from typing import Optional, List, Dict
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.models.trip import Trip, TripStop
from app.models.city import City
from app.models.itinerary import ItineraryActivity
from app.models.cost import CostEntry
from app.models.share import TripShare, generate_share_token
from app.models.user import User
from app.services.trip_service import get_trip_or_404
from app.schemas.share import ShareResponse, PublicTripResponse, PublicTripStopResponse, CopyTripResponse

def create_or_get_share(db: Session, trip_id: str, user_id: str) -> ShareResponse:
    trip = get_trip_or_404(db, trip_id, user_id=user_id)
    
    share = db.query(TripShare).filter(TripShare.trip_id == trip.id).first()
    if not share:
        share = TripShare(
            trip_id=trip.id,
            share_token=generate_share_token(),
            is_active=True
        )
        db.add(share)
    else:
        share.is_active = True
        share.revoked_at = None
        
    trip.visibility = "public"
    db.commit()
    db.refresh(share)
    
    return ShareResponse(
        trip_id=trip.id,
        share_token=share.share_token,
        share_url=f"/share/{share.share_token}",
        is_active=share.is_active,
        created_at=share.created_at
    )

def revoke_share(db: Session, trip_id: str, user_id: str):
    trip = get_trip_or_404(db, trip_id, user_id=user_id)
    share = db.query(TripShare).filter(TripShare.trip_id == trip.id).first()
    if share:
        share.is_active = False
        share.revoked_at = datetime.now(timezone.utc)
    trip.visibility = "private"
    db.commit()
    return {"message": "Public share access revoked", "trip_id": trip_id}

def get_public_itinerary(db: Session, share_token: str) -> PublicTripResponse:
    share = db.query(TripShare).filter(TripShare.share_token == share_token, TripShare.is_active == True).first()
    if not share:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Public itinerary not found or sharing has been revoked."
        )
        
    trip = db.query(Trip).filter(Trip.id == share.trip_id, Trip.deleted_at.is_(None)).first()
    if not trip:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Trip not found")
        
    stops_db = db.query(TripStop).filter(TripStop.trip_id == trip.id).order_by(TripStop.position).all()
    stops_response = []
    destinations = []
    total_acts = 0
    
    for s in stops_db:
        city_name = s.city.name if s.city else "Destination"
        country = s.city.country if s.city else ""
        region = s.city.region if s.city else None
        city_img = s.city.image_url if s.city else None
        destinations.append(city_name)
        
        acts = db.query(ItineraryActivity).filter(ItineraryActivity.stop_id == s.id).order_by(ItineraryActivity.position, ItineraryActivity.date, ItineraryActivity.start_time).all()
        total_acts += len(acts)
        
        acts_dict = []
        for a in acts:
            acts_dict.append({
                "id": a.id,
                "title": a.title,
                "description": a.description,
                "category": a.category,
                "date": a.date,
                "start_time": a.start_time,
                "end_time": a.end_time,
                "estimated_cost": a.estimated_cost,
                "currency": a.currency,
                "position": a.position
            })
            
        stops_response.append(PublicTripStopResponse(
            id=s.id,
            city_name=city_name,
            country=country,
            region=region,
            city_image_url=city_img,
            start_date=s.start_date,
            end_date=s.end_date,
            position=s.position,
            notes=s.notes,
            activities=acts_dict
        ))
        
    # Public sanitized budget summary
    costs = db.query(CostEntry).filter(CostEntry.trip_id == trip.id).all()
    total_cost = sum(c.amount for c in costs)
    
    category_totals = {"transport": 0.0, "stay": 0.0, "activities": 0.0, "meals": 0.0, "other": 0.0}
    for c in costs:
        cat = c.category.lower() if c.category else "other"
        if cat in category_totals:
            category_totals[cat] += c.amount
        else:
            category_totals["other"] += c.amount
            
    d1 = datetime.strptime(trip.start_date, "%Y-%m-%d")
    d2 = datetime.strptime(trip.end_date, "%Y-%m-%d")
    total_days = max(1, (d2 - d1).days + 1)
    
    owner_display = f"{trip.owner.first_name} {trip.owner.last_name[0]}." if (trip.owner and trip.owner.last_name) else (trip.owner.first_name if trip.owner else "Traveler")
    
    return PublicTripResponse(
        share_token=share.share_token,
        name=trip.name,
        description=trip.description,
        cover_photo_url=trip.cover_photo_url,
        start_date=trip.start_date,
        end_date=trip.end_date,
        currency=trip.currency,
        owner_name=owner_display,
        total_days=total_days,
        stops_count=len(stops_db),
        activities_count=total_acts,
        destinations=destinations,
        stops=stops_response,
        budget_summary={
            "total_estimated_cost": round(total_cost, 2),
            "average_per_day": round(total_cost / total_days, 2),
            "categories": category_totals
        },
        created_at=trip.created_at
    )

def copy_public_trip(db: Session, share_token: str, user: User) -> CopyTripResponse:
    share = db.query(TripShare).filter(TripShare.share_token == share_token, TripShare.is_active == True).first()
    if not share:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Shared itinerary not found or invalid"
        )
        
    orig_trip = db.query(Trip).filter(Trip.id == share.trip_id, Trip.deleted_at.is_(None)).first()
    if not orig_trip:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Original trip not found")
        
    # Deep clone trip
    new_trip = Trip(
        owner_id=user.id,
        name=f"Copy of {orig_trip.name}",
        description=orig_trip.description,
        cover_photo_url=orig_trip.cover_photo_url,
        start_date=orig_trip.start_date,
        end_date=orig_trip.end_date,
        status="planning",
        visibility="private",
        currency=orig_trip.currency,
        budget_threshold=orig_trip.budget_threshold,
        daily_budget_limit=orig_trip.daily_budget_limit
    )
    db.add(new_trip)
    db.flush()
    
    # Map old stop IDs to new stop IDs
    stop_id_map = {}
    activity_id_map = {}
    
    orig_stops = db.query(TripStop).filter(TripStop.trip_id == orig_trip.id).order_by(TripStop.position).all()
    for s in orig_stops:
        new_stop = TripStop(
            trip_id=new_trip.id,
            city_id=s.city_id,
            start_date=s.start_date,
            end_date=s.end_date,
            position=s.position,
            notes=s.notes
        )
        db.add(new_stop)
        db.flush()
        stop_id_map[s.id] = new_stop.id
        
        orig_acts = db.query(ItineraryActivity).filter(ItineraryActivity.stop_id == s.id).order_by(ItineraryActivity.position).all()
        for a in orig_acts:
            new_act = ItineraryActivity(
                stop_id=new_stop.id,
                activity_id=a.activity_id,
                title=a.title,
                description=a.description,
                category=a.category,
                date=a.date,
                start_time=a.start_time,
                end_time=a.end_time,
                estimated_cost=a.estimated_cost,
                currency=a.currency,
                position=a.position
            )
            db.add(new_act)
            db.flush()
            activity_id_map[a.id] = new_act.id
            
    # Clone cost entries
    orig_costs = db.query(CostEntry).filter(CostEntry.trip_id == orig_trip.id).all()
    for c in orig_costs:
        new_cost = CostEntry(
            trip_id=new_trip.id,
            stop_id=stop_id_map.get(c.stop_id),
            itinerary_activity_id=activity_id_map.get(c.itinerary_activity_id),
            category=c.category,
            amount=c.amount,
            currency=c.currency,
            date=c.date,
            description=c.description,
            source=c.source
        )
        db.add(new_cost)
        
    db.commit()
    return CopyTripResponse(
        message="Trip copied successfully to your account!",
        new_trip_id=new_trip.id,
        trip_name=new_trip.name
    )

def get_community_itineraries(
    db: Session,
    q: Optional[str] = None,
    destination: Optional[str] = None,
    limit: int = 20,
    offset: int = 0
) -> List[Dict]:
    query = db.query(TripShare).join(Trip).filter(
        TripShare.is_active == True,
        Trip.deleted_at.is_(None)
    )
    
    if q:
        search_fmt = f"%{q.lower()}%"
        query = query.filter(Trip.name.ilike(search_fmt) | Trip.description.ilike(search_fmt))
        
    shares = query.order_by(TripShare.created_at.desc()).offset(offset).limit(limit).all()
    results = []
    
    for sh in shares:
        t = sh.trip
        stops = db.query(TripStop).filter(TripStop.trip_id == t.id).order_by(TripStop.position).all()
        dest_names = [s.city.name for s in stops if s.city]
        
        if destination and destination.lower() not in [d.lower() for d in dest_names]:
            continue
            
        costs = db.query(CostEntry).filter(CostEntry.trip_id == t.id).all()
        total_cost = sum(c.amount for c in costs)
        
        d1 = datetime.strptime(t.start_date, "%Y-%m-%d")
        d2 = datetime.strptime(t.end_date, "%Y-%m-%d")
        total_days = max(1, (d2 - d1).days + 1)
        
        owner_name = f"{t.owner.first_name} {t.owner.last_name[0]}." if (t.owner and t.owner.last_name) else (t.owner.first_name if t.owner else "Traveler")
        
        results.append({
            "share_token": sh.share_token,
            "trip_id": t.id,
            "name": t.name,
            "description": t.description,
            "cover_photo_url": t.cover_photo_url,
            "start_date": t.start_date,
            "end_date": t.end_date,
            "total_days": total_days,
            "owner_name": owner_name,
            "destinations": dest_names,
            "stops_count": len(stops),
            "total_estimated_cost": round(total_cost, 2),
            "currency": t.currency,
            "created_at": sh.created_at
        })
        
    return results
