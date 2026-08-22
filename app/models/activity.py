import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, Float, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base

def generate_uuid():
    return str(uuid.uuid4())

def utc_now():
    return datetime.now(timezone.utc)

class Activity(Base):
    __tablename__ = "activities"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    city_id = Column(String(36), ForeignKey("cities.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(200), nullable=False, index=True)
    category = Column(String(50), nullable=False, index=True)  # 'Sightseeing', 'Food & Dining', 'Adventure', 'Culture', 'Nature', 'Relaxation', 'Nightlife'
    description = Column(Text, nullable=True)
    image_url = Column(String(500), nullable=True)
    estimated_cost = Column(Float, default=0.0)
    currency = Column(String(10), default="USD")
    estimated_duration_minutes = Column(Integer, default=120)
    popularity_score = Column(Integer, default=85)
    created_at = Column(DateTime, default=utc_now)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)

    # Relationships
    city = relationship("City", back_populates="activities")
    itinerary_activities = relationship("ItineraryActivity", back_populates="activity")
