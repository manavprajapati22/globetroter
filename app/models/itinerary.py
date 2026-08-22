import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, Float, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base

def generate_uuid():
    return str(uuid.uuid4())

def utc_now():
    return datetime.now(timezone.utc)

class ItineraryActivity(Base):
    __tablename__ = "itinerary_activities"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    stop_id = Column(String(36), ForeignKey("trip_stops.id", ondelete="CASCADE"), nullable=False, index=True)
    activity_id = Column(String(36), ForeignKey("activities.id", ondelete="SET NULL"), nullable=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    category = Column(String(50), default="Activities")
    date = Column(String(10), nullable=False)  # YYYY-MM-DD
    start_time = Column(String(10), nullable=True)  # HH:MM
    end_time = Column(String(10), nullable=True)    # HH:MM
    estimated_cost = Column(Float, default=0.0)
    currency = Column(String(10), default="USD")
    position = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime, default=utc_now)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)

    # Relationships
    stop = relationship("TripStop", back_populates="activities")
    activity = relationship("Activity", back_populates="itinerary_activities")
    cost_entries = relationship("CostEntry", back_populates="itinerary_activity", cascade="all, delete-orphan")
