import uuid
import secrets
from datetime import datetime, timezone
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base

def generate_uuid():
    return str(uuid.uuid4())

def generate_share_token():
    return secrets.token_urlsafe(16)

def utc_now():
    return datetime.now(timezone.utc)

class TripShare(Base):
    __tablename__ = "trip_shares"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    trip_id = Column(String(36), ForeignKey("trips.id", ondelete="CASCADE"), unique=True, nullable=False, index=True)
    share_token = Column(String(64), unique=True, nullable=False, index=True, default=generate_share_token)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=utc_now)
    revoked_at = Column(DateTime, nullable=True)

    # Relationships
    trip = relationship("Trip", back_populates="share")
