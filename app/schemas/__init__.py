from app.schemas.auth import RegisterRequest, LoginRequest, ForgotPasswordRequest, ResetPasswordRequest, TokenResponse, UserResponse
from app.schemas.user import UserProfileUpdate, ChangePasswordRequest, SavedDestinationResponse
from app.schemas.city import CityResponse, CityCreate
from app.schemas.activity import ActivityResponse, ActivityCreate
from app.schemas.trip import TripCreate, TripUpdate, TripDetailResponse, TripSummaryResponse
from app.schemas.stop import StopCreate, StopUpdate, StopResponse, StopReorderRequest
from app.schemas.itinerary import ItineraryActivityCreate, ItineraryActivityUpdate, ItineraryActivityResponse, ActivityReorderRequest
from app.schemas.budget import CostEntryCreate, CostEntryUpdate, CostEntryResponse, BudgetSummaryResponse
from app.schemas.share import ShareResponse, PublicTripResponse, CopyTripResponse
from app.schemas.admin import AdminAnalyticsResponse, AdminUserUpdate, AnalyticsKPIMetrics

TripResponse = TripDetailResponse
