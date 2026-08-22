from typing import Optional, List, Dict, Any
from sqlalchemy import select
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.city import City, SavedDestination
from app.models.activity import Activity
from app.schemas.city import CityResponse
from app.schemas.activity import ActivityResponse
from app.schemas.user import SavedDestinationResponse

def get_cities(
    db: Session,
    q: Optional[str] = None,
    country: Optional[str] = None,
    state: Optional[str] = None,
    region: Optional[str] = None,
    cost_index: Optional[str] = None,
    category: Optional[str] = None,
    min_rating: Optional[float] = None,
    sort_by: Optional[str] = "popularity_desc",
    current_user_id: Optional[str] = None,
    limit: int = 50,
    offset: int = 0
) -> List[CityResponse]:
    query = db.query(City)
    
    if q:
        search_fmt = f"%{q.lower().strip()}%"
        # Subquery for cities that have activities matching search keyword
        matching_activity_city_ids = select(Activity.city_id).filter(
            Activity.name.ilike(search_fmt) | Activity.description.ilike(search_fmt) | Activity.category.ilike(search_fmt)
        )

        query = query.filter(
            City.name.ilike(search_fmt) |
            City.country.ilike(search_fmt) |
            City.region.ilike(search_fmt) |
            (City.state.isnot(None) & City.state.ilike(search_fmt)) |
            (City.description.isnot(None) & City.description.ilike(search_fmt)) |
            (City.category.isnot(None) & City.category.ilike(search_fmt)) |
            City.id.in_(matching_activity_city_ids)
        )
    if country:
        query = query.filter(City.country.ilike(country))
    if state and state.lower() != "all":
        query = query.filter(City.state.ilike(state))
    if region and region.lower() != "all":
        query = query.filter(City.region.ilike(region))
    if cost_index and cost_index.lower() != "all":
        query = query.filter(City.cost_index == cost_index)
    if category and category.lower() != "all":
        query = query.filter(City.category.ilike(f"%{category}%"))
    if min_rating is not None and min_rating > 0:
        query = query.filter(City.rating >= min_rating)
        
    # Sorting
    if sort_by == "rating_desc":
        query = query.order_by(City.rating.desc(), City.popularity_score.desc())
    elif sort_by == "name_asc":
        query = query.order_by(City.name.asc())
    elif sort_by == "budget_asc":
        query = query.order_by(City.cost_index.asc(), City.popularity_score.desc())
    elif sort_by == "budget_desc":
        query = query.order_by(City.cost_index.desc(), City.popularity_score.desc())
    else:  # popularity_desc or default
        query = query.order_by(City.popularity_score.desc(), City.rating.desc(), City.name.asc())

    cities = query.offset(offset).limit(limit).all()
    
    saved_ids = set()
    if current_user_id:
        saved = db.query(SavedDestination.city_id).filter(SavedDestination.user_id == current_user_id).all()
        saved_ids = {s[0] for s in saved}
        
    results = []
    for c in cities:
        item = CityResponse.model_validate(c)
        item.is_saved = c.id in saved_ids
        results.append(item)
        
    return results

def get_city_by_id(db: Session, city_id: str, current_user_id: Optional[str] = None) -> CityResponse:
    c = db.query(City).filter(City.id == city_id).first()
    if not c:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="City not found")
    
    is_saved = False
    if current_user_id:
        is_saved = db.query(SavedDestination).filter(
            SavedDestination.user_id == current_user_id,
            SavedDestination.city_id == city_id
        ).first() is not None
        
    item = CityResponse.model_validate(c)
    item.is_saved = is_saved
    return item

def get_activities(
    db: Session,
    q: Optional[str] = None,
    city_id: Optional[str] = None,
    category: Optional[str] = None,
    min_cost: Optional[float] = None,
    max_cost: Optional[float] = None,
    max_duration: Optional[int] = None,
    limit: int = 50,
    offset: int = 0
) -> List[ActivityResponse]:
    query = db.query(Activity).join(City, Activity.city_id == City.id)
    
    if city_id:
        query = query.filter(Activity.city_id == city_id)
    if q:
        search_fmt = f"%{q.lower().strip()}%"
        query = query.filter(
            Activity.name.ilike(search_fmt) |
            Activity.description.ilike(search_fmt) |
            Activity.category.ilike(search_fmt) |
            City.name.ilike(search_fmt) |
            (City.state.isnot(None) & City.state.ilike(search_fmt))
        )
    if category and category.lower() != "all":
        query = query.filter(Activity.category.ilike(category))
    if min_cost is not None:
        query = query.filter(Activity.estimated_cost >= min_cost)
    if max_cost is not None:
        query = query.filter(Activity.estimated_cost <= max_cost)
    if max_duration is not None:
        query = query.filter(Activity.estimated_duration_minutes <= max_duration)
        
    activities = query.order_by(Activity.popularity_score.desc(), Activity.name.asc()).offset(offset).limit(limit).all()
    
    results = []
    for a in activities:
        results.append(ActivityResponse(
            id=a.id,
            city_id=a.city_id,
            city_name=a.city.name if a.city else None,
            country=a.city.country if a.city else None,
            name=a.name,
            category=a.category,
            description=a.description,
            image_url=a.image_url,
            estimated_cost=a.estimated_cost,
            currency=a.currency,
            estimated_duration_minutes=a.estimated_duration_minutes,
            popularity_score=a.popularity_score
        ))
    return results

def get_user_saved_destinations(db: Session, user_id: str) -> List[SavedDestinationResponse]:
    saved = db.query(SavedDestination).filter(SavedDestination.user_id == user_id).order_by(SavedDestination.created_at.desc()).all()
    results = []
    for s in saved:
        if s.city:
            results.append(SavedDestinationResponse(
                city_id=s.city_id,
                city_name=s.city.name,
                country=s.city.country,
                region=s.city.region,
                image_url=s.city.image_url,
                cost_index=s.city.cost_index,
                saved_at=s.created_at
            ))
    return results

def toggle_save_destination(db: Session, user_id: str, city_id: str) -> Dict[str, Any]:
    city = db.query(City).filter(City.id == city_id).first()
    if not city:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="City not found")
        
    existing = db.query(SavedDestination).filter(
        SavedDestination.user_id == user_id,
        SavedDestination.city_id == city_id
    ).first()
    
    if existing:
        db.delete(existing)
        db.commit()
        return {"is_saved": False, "message": f"Removed {city.name} from saved destinations"}
    else:
        new_save = SavedDestination(user_id=user_id, city_id=city_id)
        db.add(new_save)
        db.commit()
        return {"is_saved": True, "message": f"Saved {city.name} to destinations"}
