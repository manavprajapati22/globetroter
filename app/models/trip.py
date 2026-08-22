import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, Float, Text, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from app.database import Base

def generate_uuid():
    return str(uuid.uuid4())

def utc_now():
    return datetime.now(timezone.utc)

class Trip(Base):
    __tablename__ = "trips"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    owner_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    cover_photo_url = Column(String(500), nullable=True)
    start_date = Column(String(10), nullable=False)  # YYYY-MM-DD
    end_date = Column(String(10), nullable=False)    # YYYY-MM-DD
    status = Column(String(30), default="planning")  # 'planning', 'upcoming', 'ongoing', 'completed'
    visibility = Column(String(20), default="private") # 'private', 'public'
    currency = Column(String(10), default="USD")
    budget_threshold = Column(Float, nullable=True) # Optional total budget limit for alerts
    daily_budget_limit = Column(Float, nullable=True) # Optional daily limit for over-budget alerts
    created_at = Column(DateTime, default=utc_now)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)
    deleted_at = Column(DateTime, nullable=True)

    # Relationships
    owner = relationship("User", back_populates="trips")
    stops = relationship("TripStop", back_populates="trip", cascade="all, delete-orphan", order_by="TripStop.position")
    costs = relationship("CostEntry", back_populates="trip", cascade="all, delete-orphan")
    share = relationship("TripShare", back_populates="trip", uselist=False, cascade="all, delete-orphan")

class TripStop(Base):
    __tablename__ = "trip_stops"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    trip_id = Column(String(36), ForeignKey("trips.id", ondelete="CASCADE"), nullable=False, index=True)
    city_id = Column(String(36), ForeignKey("cities.id", ondelete="RESTRICT"), nullable=False, index=True)
    start_date = Column(String(10), nullable=False)  # YYYY-MM-DD
    end_date = Column(String(10), nullable=False)    # YYYY-MM-DD
    position = Column(Integer, nullable=False)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=utc_now)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)

    __table_args__ = (
        UniqueConstraint("trip_id", "position", name="uq_trip_stop_position"),
    )

    # Relationships
    trip = relationship("Trip", back_populates="stops")
    city = relationship("City", back_populates="stops")
    activities = relationship("ItineraryActivity", back_populates="stop", cascade="all, delete-orphan", order_by="ItineraryActivity.position")
    costs = relationship("CostEntry", back_populates="stop", cascade="all, delete-orphan")
