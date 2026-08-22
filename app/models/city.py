import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, Float, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base

def generate_uuid():
    return str(uuid.uuid4())

def utc_now():
    return datetime.now(timezone.utc)

class City(Base):
    __tablename__ = "cities"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    name = Column(String(100), nullable=False, index=True)
    country = Column(String(100), nullable=False, index=True)
    region = Column(String(100), nullable=True, index=True)
    state = Column(String(100), nullable=True, index=True)
    cost_index = Column(String(10), default="₹₹")  # ₹, ₹₹, ₹₹₹, ₹₹₹₹ or $, $$, $$$, $$$$
    popularity_score = Column(Integer, default=80)
    rating = Column(Float, default=4.5)
    best_time = Column(String(100), nullable=True)
    average_budget = Column(String(100), nullable=True)
    category = Column(String(100), nullable=True)
    image_url = Column(String(500), nullable=True)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=utc_now)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)

    # Relationships
    activities = relationship("Activity", back_populates="city", cascade="all, delete-orphan")
    stops = relationship("TripStop", back_populates="city")
    saved_by = relationship("SavedDestination", back_populates="city", cascade="all, delete-orphan")

class SavedDestination(Base):
    __tablename__ = "saved_destinations"

    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    city_id = Column(String(36), ForeignKey("cities.id", ondelete="CASCADE"), primary_key=True)
    created_at = Column(DateTime, default=utc_now)

    # Relationships
    user = relationship("User", back_populates="saved_destinations")
    city = relationship("City", back_populates="saved_by")
