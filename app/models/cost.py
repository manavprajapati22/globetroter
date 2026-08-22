import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Float, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base

def generate_uuid():
    return str(uuid.uuid4())

def utc_now():
    return datetime.now(timezone.utc)

class CostEntry(Base):
    __tablename__ = "cost_entries"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    trip_id = Column(String(36), ForeignKey("trips.id", ondelete="CASCADE"), nullable=False, index=True)
    stop_id = Column(String(36), ForeignKey("trip_stops.id", ondelete="SET NULL"), nullable=True, index=True)
    itinerary_activity_id = Column(String(36), ForeignKey("itinerary_activities.id", ondelete="SET NULL"), nullable=True)
    category = Column(String(50), nullable=False)  # 'transport', 'stay', 'activities', 'meals', 'other'
    amount = Column(Float, nullable=False, default=0.0)
    currency = Column(String(10), default="USD")
    date = Column(String(10), nullable=True)  # YYYY-MM-DD
    description = Column(String(255), nullable=False)
    source = Column(String(30), default="manual")  # 'manual', 'activity', 'stop'
    created_at = Column(DateTime, default=utc_now)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)

    # Relationships
    trip = relationship("Trip", back_populates="costs")
    stop = relationship("TripStop", back_populates="costs")
    itinerary_activity = relationship("ItineraryActivity", back_populates="cost_entries")
