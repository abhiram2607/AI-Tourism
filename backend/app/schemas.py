"""Pydantic request/response schemas."""
from typing import Dict, List, Optional

from pydantic import BaseModel, EmailStr, Field


# ---------------- auth ----------------
class RegisterRequest(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class AuthResponse(BaseModel):
    token: str
    user: Dict


# ---------------- RAG ----------------
class QueryRequest(BaseModel):
    query: str = Field(min_length=2, max_length=2000)
    session_id: Optional[str] = None
    history: Optional[List[Dict]] = None


class RecommendationRequest(BaseModel):
    destination: str = "Varanasi"
    interests: List[str] = []
    budget: Optional[str] = None  # Budget | Mid-range | Luxury
    traveller_type: Optional[str] = None  # Solo | Couple | Family | Senior | Group
    accessibility: List[str] = []
    session_id: Optional[str] = None


class ItineraryRequest(BaseModel):
    destination: str = "Varanasi"
    days: int = Field(default=2, ge=1, le=7)
    interests: List[str] = []
    budget: Optional[str] = None
    traveller_type: Optional[str] = None
    accessibility: List[str] = []
    starting_point: Optional[str] = None
    session_id: Optional[str] = None


class RAGResponse(BaseModel):
    answer: str
    sources: List[Dict]
    assets: List[Dict]
    retrieval: Dict
    intent: str
    trace_id: Optional[str]
    latency_ms: int
    stage_latency: Dict
    grounded: bool
    query_log_id: Optional[str] = None


# ---------------- feedback ----------------
class FeedbackRequest(BaseModel):
    trace_id: Optional[str] = None
    query_log_id: Optional[str] = None
    rating: int = Field(ge=0, le=1)  # 1 = helpful, 0 = not helpful
    comment: Optional[str] = Field(default=None, max_length=1000)


class IngestRequest(BaseModel):
    reset: bool = False
    only: Optional[List[str]] = None
