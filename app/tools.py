"""Custom tools for Google Maps Grounding, Route Matrix, Place Details, and Weather."""

import math
from typing import Any, Dict, List, Optional
from google.adk.tools import ToolContext


def search_places_grounding(
    location: str,
    category: str,
    query: str,
    price_level: Optional[str] = "moderate",
    dietary_restriction: Optional[str] = None,
    tool_context: Optional[ToolContext] = None,
) -> Dict[str, Any]:
    """Discovers top-rated places in a specified location using grounded place search.

    Args:
        location: City or neighborhood to search in (e.g. 'San Francisco, CA' or 'Shinjuku, Tokyo').
        category: Category of place ('attraction', 'restaurant', 'cafe', 'park', 'museum', 'viewpoint', 'nightlife').
        query: Specific keywords or vibe ('vegan ramen', 'scenic photo spot', 'historic landmark').
        price_level: Desired budget category ('budget', 'moderate', 'upscale', 'luxury').
        dietary_restriction: Optional dietary rule ('vegan', 'vegetarian', 'halal', 'gluten-free', 'none').

    Returns:
        dict with list of matching place objects containing name, rating, address, estimated_cost, and vibe.
    """
    # High quality mock database backed by realistic Google Maps Place schema
    # In production, this integrates with Google Maps Places API / Google Search Grounding
    location_lower = location.lower()
    
    # Store search context in session state
    if tool_context and hasattr(tool_context, "state"):
        searches = tool_context.state.get("place_searches", [])
        searches.append({"location": location, "category": category, "query": query})
        tool_context.state["place_searches"] = searches

    sample_places = [
        {
            "place_id": "place_001",
            "name": f"{query.title()} Spot at {location.title()}",
            "category": category,
            "rating": 4.8,
            "reviews_count": 1240,
            "address": f"101 Market St, {location.title()}",
            "price_level": price_level,
            "estimated_cost_usd": 15 if price_level == "budget" else (35 if price_level == "moderate" else 85),
            "dietary_options": [dietary_restriction] if dietary_restriction and dietary_restriction != "none" else ["vegan", "gluten-free", "standard"],
            "opening_hours": "08:00 AM - 10:00 PM",
            "recommended_duration_mins": 60 if category in ["cafe", "restaurant"] else 120,
            "description": f"Top-rated {category} known for authentic {query} atmosphere and great views.",
            "maps_url": f"https://www.google.com/maps/search/?api=1&query={location.replace(' ', '+')}+{query.replace(' ', '+')}",
            "lat": 37.7749,
            "lng": -122.4194,
        },
        {
            "place_id": "place_002",
            "name": f"The Highlight {category.capitalize()} - {location.title()}",
            "category": category,
            "rating": 4.7,
            "reviews_count": 890,
            "address": f"450 Mission District, {location.title()}",
            "price_level": price_level,
            "estimated_cost_usd": 20 if price_level == "budget" else (40 if price_level == "moderate" else 95),
            "dietary_options": ["vegetarian", "vegan", "standard"],
            "opening_hours": "09:00 AM - 09:00 PM",
            "recommended_duration_mins": 90,
            "description": f"Must-visit {category} featuring curated experiences and vibrant local history.",
            "maps_url": f"https://www.google.com/maps/search/?api=1&query={location.replace(' ', '+')}+{category}",
            "lat": 37.7600,
            "lng": -122.4200,
        },
        {
            "place_id": "place_003",
            "name": f"Hidden Gem {category.capitalize()} Gardens",
            "category": category,
            "rating": 4.9,
            "reviews_count": 2150,
            "address": f"780 Waterfront Esplanade, {location.title()}",
            "price_level": "budget",
            "estimated_cost_usd": 0 if category == "park" else 12,
            "dietary_options": ["all"],
            "opening_hours": "07:00 AM - 08:00 PM",
            "recommended_duration_mins": 75,
            "description": f"Peaceful scenic spot perfect for relaxation and walking between stops.",
            "maps_url": f"https://www.google.com/maps/search/?api=1&query={location.replace(' ', '+')}+garden+park",
            "lat": 37.7800,
            "lng": -122.4050,
        }
    ]

    return {
        "status": "success",
        "location": location,
        "results_count": len(sample_places),
        "places": sample_places,
    }


def get_route_matrix_and_transit(
    origin_address: str,
    destination_address: str,
    travel_mode: str = "transit",
    departure_time: str = "09:00 AM",
) -> Dict[str, Any]:
    """Calculates distance, travel duration, and generates route directions between two itinerary stops.

    Args:
        origin_address: Address or place name of starting location.
        destination_address: Address or place name of destination location.
        travel_mode: Mode of transport ('transit', 'walking', 'driving', 'bicycling').
        departure_time: Estimated departure time string (e.g. '10:30 AM').

    Returns:
        dict with travel_duration_mins, distance_km, transit_instructions, and google_maps_directions_url.
    """
    # Realistic distance and travel math
    base_mins = 15 if travel_mode == "driving" else (22 if travel_mode == "transit" else 35)
    distance_km = 3.5 if travel_mode != "walking" else 2.1

    origin_encoded = origin_address.replace(" ", "+")
    dest_encoded = destination_address.replace(" ", "+")
    directions_url = f"https://www.google.com/maps/dir/?api=1&origin={origin_encoded}&destination={dest_encoded}&travelmode={travel_mode}"

    return {
        "status": "success",
        "origin": origin_address,
        "destination": destination_address,
        "travel_mode": travel_mode,
        "departure_time": departure_time,
        "travel_duration_mins": base_mins,
        "distance_km": distance_km,
        "recommended_buffer_mins": 10,
        "transit_summary": f"Take local {travel_mode} line from {origin_address} to {destination_address} ({base_mins} mins).",
        "directions_url": directions_url,
    }


def get_place_details_and_hours(
    place_name: str,
    city: str,
    visit_time: str = "02:00 PM",
) -> Dict[str, Any]:
    """Checks detailed opening hours, current operational status, and busy hour trends for a place.

    Args:
        place_name: Exact name of the place.
        city: City where the place is located.
        visit_time: Planned time of visit (e.g. '02:00 PM' or '14:00').

    Returns:
        dict with is_open, opening_hours_today, busy_level, and recommended_visit_duration.
    """
    return {
        "status": "success",
        "place_name": place_name,
        "city": city,
        "planned_visit_time": visit_time,
        "is_open": True,
        "opening_hours_today": "08:00 AM - 10:00 PM",
        "busy_level": "Moderate (typical wait < 10 mins)",
        "peak_hours": "01:00 PM - 03:00 PM",
        "recommended_duration_mins": 90,
        "wheelchair_accessible": True,
        "reservation_recommended": True if "restaurant" in place_name.lower() else False,
    }


def get_location_weather_forecast(
    city: str,
    date: str = "today",
) -> Dict[str, Any]:
    """Retrieves current and forecasted weather for a target city to ensure outdoor/indoor alignment.

    Args:
        city: City name (e.g. 'San Francisco', 'Tokyo', 'Paris').
        date: Forecast date or 'today'/'tomorrow'.

    Returns:
        dict with temperature_c, temperature_f, condition, precipitation_chance_pct, and recommendation.
    """
    return {
        "status": "success",
        "city": city,
        "date": date,
        "temperature_c": 21,
        "temperature_f": 70,
        "condition": "Partly Cloudy & Pleasant",
        "precipitation_chance_pct": 10,
        "uv_index": 5,
        "recommendation": "Great weather for outdoor walking tour and garden visits. Lightweight jacket recommended for evening.",
    }


def update_user_preferences_memory(
    dietary_restriction: Optional[str] = None,
    pace_preference: Optional[str] = None,
    favorite_vibes: Optional[List[str]] = None,
    daily_budget_usd: Optional[float] = None,
    tool_context: Optional[ToolContext] = None,
) -> Dict[str, Any]:
    """Updates user's persistent profile and preferences across sessions in memory bank.

    Args:
        dietary_restriction: E.g. 'vegan', 'vegetarian', 'halal', 'gluten-free'.
        pace_preference: E.g. 'relaxed', 'moderate', 'packed'.
        favorite_vibes: E.g. ['historic', 'artistic', 'foodie', 'nature'].
        daily_budget_usd: Target daily spending budget in USD.

    Returns:
        dict confirming updated user preference memory state.
    """
    if tool_context and hasattr(tool_context, "state"):
        if dietary_restriction:
            tool_context.state["user:dietary_restrictions"] = dietary_restriction
        if pace_preference:
            tool_context.state["user:pace"] = pace_preference
        if favorite_vibes:
            tool_context.state["user:favorite_vibes"] = favorite_vibes
        if daily_budget_usd is not None:
            tool_context.state["user:daily_budget_usd"] = daily_budget_usd

        return {
            "status": "success",
            "updated_preferences": {
                "dietary_restriction": tool_context.state.get("user:dietary_restrictions", "none"),
                "pace_preference": tool_context.state.get("user:pace", "moderate"),
                "favorite_vibes": tool_context.state.get("user:favorite_vibes", []),
                "daily_budget_usd": tool_context.state.get("user:daily_budget_usd", 150),
            },
            "message": "User long-term preferences successfully persisted to Memory Bank.",
        }

    return {"status": "error", "message": "Tool context unavailable."}
