from pydantic import BaseModel
from typing import List, Optional


# =======================
# 📄 COMMON SOURCE
# =======================
class SourceDocument(BaseModel):
    name: str
    country: Optional[str] = None


# =======================
# 🧠 CHAT
# =======================
class ChatQuery(BaseModel):
    session_id: str
    question: str


class ChatResponse(BaseModel):
    status: str = "success"
    answer: str
    sources: List[SourceDocument]
    is_new_session: bool


# =======================
# 🔍 SEARCH
# =======================
class SearchQuery(BaseModel):
    query: str


class SearchResponse(BaseModel):
    results: List[SourceDocument]


# =======================
# ✈️ RECOMMENDATION
# =======================
class RecommendQuery(BaseModel):
    interests: List[str]
    budget: str


class RecommendResponse(BaseModel):
    recommendations: str


# =======================
# 🗺️ ITINERARY
# =======================
class ItineraryQuery(BaseModel):
    destination: str
    days: int


class ItineraryResponse(BaseModel):
    itinerary_plan: str


# =======================
# ✈️ OPTIONAL DATA
# =======================
class FlightData(BaseModel):
    airline: Optional[str]
    price: Optional[float]
    origin: Optional[str]
    destination: Optional[str]


class HotelData(BaseModel):
    name: Optional[str]
    price: Optional[float]
    rating: Optional[float]