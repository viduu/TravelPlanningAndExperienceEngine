from pydantic import BaseModel
from typing import List, Dict, Optional, Any

class UserPreferences(BaseModel):
    adventure_level: str
    culinary_focus: List[str]
    pace: str

class UserConstraints(BaseModel):
    budget_limit: float
    mobility_requirements: Optional[str] = ""
    dietary_restrictions: List[str] = []

class ItineraryRequest(BaseModel):
    destination: str
    duration_days: int
    preferences: UserPreferences
    constraints: UserConstraints

class RefineRequest(BaseModel):
    current_itinerary: Dict[str, Any]
    update_context: str

class ChatRequest(BaseModel):
    persona: str
    message: str
    history: List[Dict[str, Any]] = []
    context: Optional[Dict[str, Any]] = None   # booking/destination context

class FlightSearchRequest(BaseModel):
    origin: str
    destination: str
    date: str
    passengers: int = 1
    cabin_class: Optional[str] = "Economy"

class HotelSearchRequest(BaseModel):
    destination: str
    check_in: str
    check_out: str
    rooms: int = 1
    guests: int = 2

class ActivitySearchRequest(BaseModel):
    destination: str
    category: Optional[str] = None

class PackageSearchRequest(BaseModel):
    destination: str

class BookingRequest(BaseModel):
    type: str                    # "flight" | "hotel" | "activity"
    item_id: str
    item_data: Dict[str, Any]
    traveler_name: str
    traveler_email: str
    total_price: float

class Activity(BaseModel):
    time: str
    description: str
    location: str
    lat: float = 0.0
    lng: float = 0.0
    estimated_cost: float
    maps_url: Optional[str] = ""

class DayPlan(BaseModel):
    day: int
    activities: List[Activity]

class Package(BaseModel):
    name: str
    description: str
    price: float

class BudgetCategory(BaseModel):
    category: str
    description: str
    local_cost: float
    usd_cost: float

class ItineraryResponse(BaseModel):
    destination: str
    reasoning: Dict[str, str]
    days: List[DayPlan]
    packages: List[Package]
    budget_breakdown: List[BudgetCategory]
    total_cost_usd: float
    currency: str = "USD"
