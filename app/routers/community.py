from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.share_service import get_community_itineraries

router = APIRouter(prefix="/api/community", tags=["Community"])

@router.get("/itineraries")
def list_community_trips(
    q: Optional[str] = Query(None),
    destination: Optional[str] = Query(None),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    return get_community_itineraries(db, q=q, destination=destination, limit=limit, offset=offset)
