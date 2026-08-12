"""Unit tests for Day Mapper AI custom tools."""

import pytest
from app.tools import (
    search_places_grounding,
    get_route_matrix_and_transit,
    get_place_details_and_hours,
    get_location_weather_forecast,
    update_user_preferences_memory,
)


class MockToolContext:
    def __init__(self):
        self.state = {}


def test_search_places_grounding():
    ctx = MockToolContext()
    result = search_places_grounding(
        location="San Francisco, CA",
        category="restaurant",
        query="vegan ramen",
        price_level="moderate",
        dietary_restriction="vegan",
        tool_context=ctx,
    )

    assert result["status"] == "success"
    assert result["location"] == "San Francisco, CA"
    assert len(result["places"]) > 0
    first_place = result["places"][0]
    assert "name" in first_place
    assert "address" in first_place
    assert "maps_url" in first_place
    assert "https://www.google.com/maps/search/" in first_place["maps_url"]


def test_get_route_matrix_and_transit():
    result = get_route_matrix_and_transit(
        origin_address="Market St, San Francisco, CA",
        destination_address="Mission District, San Francisco, CA",
        travel_mode="transit",
        departure_time="10:00 AM",
    )

    assert result["status"] == "success"
    assert result["travel_duration_mins"] > 0
    assert result["distance_km"] > 0
    assert "google.com/maps/dir/" in result["directions_url"]


def test_get_place_details_and_hours():
    result = get_place_details_and_hours(
        place_name="Ferry Building Marketplace",
        city="San Francisco, CA",
        visit_time="11:00 AM",
    )

    assert result["status"] == "success"
    assert result["is_open"] is True
    assert "opening_hours_today" in result


def test_get_location_weather_forecast():
    result = get_location_weather_forecast(city="Tokyo", date="today")

    assert result["status"] == "success"
    assert result["temperature_c"] > 0
    assert "recommendation" in result


def test_update_user_preferences_memory():
    ctx = MockToolContext()
    result = update_user_preferences_memory(
        dietary_restriction="vegetarian",
        pace_preference="relaxed",
        favorite_vibes=["art", "coffee"],
        daily_budget_usd=200.0,
        tool_context=ctx,
    )

    assert result["status"] == "success"
    assert ctx.state["user:dietary_restrictions"] == "vegetarian"
    assert ctx.state["user:pace"] == "relaxed"
    assert ctx.state["user:daily_budget_usd"] == 200.0
