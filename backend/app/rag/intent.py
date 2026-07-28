"""Query understanding — lightweight intent routing for retrieval scoping."""
from typing import Dict, List, Optional, Tuple

INTENTS = [
    "itinerary",
    "recommendation",
    "emergency",
    "hotel",
    "restaurant",
    "festival",
    "restriction",
    "map",
    "faq",
    "tourism_qa",
]

_KEYWORDS = {
    "emergency": ["emergency", "police", "hospital", "ambulance", "helpline", "fire station", "sos", "urgent help", "medical help"],
    "itinerary": ["itinerary", "plan a", "plan my", "day trip", "day plan", "2-day", "3-day", "two day", "three day", "schedule", "trip plan", "days in"],
    "recommendation": ["recommend", "suggest", "best places", "top places", "where should", "what should i visit", "places to visit", "must visit", "must see"],
    "hotel": ["hotel", "stay", "accommodation", "lodge", "guest house", "resort", "where to stay"],
    "restaurant": ["restaurant", "food", "eat", "cafe", "cuisine", "breakfast", "lunch", "dinner", "street food", "thali", "where to eat"],
    "festival": ["festival", "dev deepawali", "holi", "diwali", "event", "celebration", "mela"],
    "restriction": ["restriction", "allowed", "prohibited", "dress code", "drone", "photography rule", "rules"],
    "map": ["map", "layout", "city overview", "accessibility map", "site map", "show me the map"],
}

# Which knowledge categories to search per intent (None => whole collection)
INTENT_CATEGORIES: Dict[str, Optional[List[str]]] = {
    "emergency": ["emergency_services"],
    "itinerary": ["attractions", "restaurants", "hotels", "travel_tips", "distance_matrix", "festivals", "restrictions"],
    "recommendation": ["attractions", "restaurants", "hotels", "festivals", "faqs"],
    "hotel": ["hotels", "faqs", "attractions"],
    "restaurant": ["restaurants", "faqs"],
    "festival": ["festivals", "faqs", "attractions"],
    "restriction": ["restrictions", "faqs", "attractions"],
    "map": None,
    "faq": None,
    "tourism_qa": None,
}


def classify(query: str) -> str:
    q = (query or "").lower()
    # emergency first — safety critical
    for intent in ["emergency", "itinerary", "map", "hotel", "restaurant", "festival", "restriction", "recommendation"]:
        if any(k in q for k in _KEYWORDS[intent]):
            return intent
    return "tourism_qa"


def wants_map(query: str) -> bool:
    q = (query or "").lower()
    return any(k in q for k in _KEYWORDS["map"])


def build_where(intent: str, city: Optional[str] = None) -> Optional[Dict]:
    """Build a Chroma metadata filter for the detected intent."""
    cats = INTENT_CATEGORIES.get(intent)
    clauses = []
    if cats:
        clauses.append({"category": {"$in": cats}})
    if city:
        clauses.append({"city": city.lower()})
    if not clauses:
        return None
    if len(clauses) == 1:
        return clauses[0]
    return {"$and": clauses}
