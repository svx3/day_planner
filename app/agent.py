"""Day Mapper AI - Multi-Agent System with Strategic Model Routing, Context Compaction & Async Memory Consolidation."""

import asyncio
from typing import Any, Dict
from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.apps.compaction import EventsCompactionConfig
from google.adk.apps.llm_event_summarizer import LlmEventSummarizer
from google.adk.models import Gemini
from google.adk.agents.callback_context import CallbackContext
from google.adk.tools import preload_memory

from app.observability import DayMapperObservabilityPlugin
from app.tools import (
    search_places_grounding,
    get_route_matrix_and_transit,
    get_place_details_and_hours,
    get_location_weather_forecast,
    update_user_preferences_memory,
)


async def initialize_session_state(callback_context: CallbackContext) -> None:
    """Initializes session state variables to prevent KeyError exceptions during dynamic prompt injection."""
    state = callback_context.state
    if "user:dietary_restrictions" not in state:
        state["user:dietary_restrictions"] = "none"
    if "user:pace" not in state:
        state["user:pace"] = "moderate"
    if "user:favorite_vibes" not in state:
        state["user:favorite_vibes"] = ["scenic", "foodie", "culture"]
    if "user:daily_budget_usd" not in state:
        state["user:daily_budget_usd"] = 150.0
    if "current_itinerary" not in state:
        state["current_itinerary"] = None
    if "approval_status" not in state:
        state["approval_status"] = "draft"


async def _async_memory_worker(callback_context: CallbackContext) -> None:
    """Dedicated background task worker for non-blocking Memory Bank consolidation."""
    if hasattr(callback_context, "add_session_to_memory"):
        try:
            await callback_context.add_session_to_memory()
        except Exception:
            pass  # Fallback when memory service is in local dev mode


async def save_session_memory_callback(callback_context: CallbackContext) -> None:
    """Spawns an asynchronous background task to consolidate session state to Memory Bank without blocking user turn."""
    asyncio.create_task(_async_memory_worker(callback_context))


# --- Strategic Model Routing ---

# 1. Location Explorer Agent - Fast Retrieval Specialist (Flash)
location_explorer_agent = Agent(
    name="location_explorer_agent",
    model="gemini-3.6-flash",
    description="Specialist agent that searches and discovers top-rated places in a city using Google Maps grounding.",
    instruction="""You are the Location Explorer Agent for Day Mapper AI.
Your purpose is to discover top-rated attractions, restaurants, cafes, viewpoints, and hidden gems that match the user's city, dietary restrictions, and vibe preferences.

Current User Preferences:
- Dietary Restrictions: {user:dietary_restrictions}
- Favorite Vibes: {user:favorite_vibes}

Rules:
1. ALWAYS use search_places_grounding to find authentic, real places with high ratings (> 4.5).
2. Filter for places that strictly observe the user's dietary restrictions ({user:dietary_restrictions}).
3. Use get_place_details_and_hours to verify operating status and peak hours.
4. Return a structured JSON-like list of candidate places with place_id, name, address, category, price level, and estimated duration.
""",
    tools=[search_places_grounding, get_place_details_and_hours],
)

# 2. Route & Timing Agent - Transit & Sequencing Specialist (Flash)
route_timing_agent = Agent(
    name="route_timing_agent",
    model="gemini-3.6-flash",
    description="Specialist agent that calculates geographical sequencing, travel times, transit matrix, and weather alignment.",
    instruction="""You are the Route & Timing Agent for Day Mapper AI.
Your purpose is to organize selected places into a geographically logical timeline and calculate transit times between consecutive stops.

Rules:
1. Use get_location_weather_forecast to check weather conditions and prioritize outdoor spots during good weather.
2. Use get_route_matrix_and_transit to calculate exact travel times (walking/transit/driving) and distance between consecutive legs.
3. Order places logically (e.g. Morning coffee -> Morning attraction -> Lunch -> Afternoon cultural spot -> Viewpoint -> Dinner).
4. Add a minimum of 15 minutes transit buffer between consecutive stops.
5. Provide actionable Google Maps directions links for each leg.
""",
    tools=[get_route_matrix_and_transit, get_location_weather_forecast],
)

# 3. Budget & Schedule Agent - Financial Allocator (Flash)
budget_schedule_agent = Agent(
    name="budget_schedule_agent",
    model="gemini-3.6-flash",
    description="Specialist agent that calculates daily costs, meal times, and balances pacing according to user budget.",
    instruction="""You are the Budget & Schedule Agent for Day Mapper AI.
Your purpose is to allocate exact time slots (09:00 AM - 09:00 PM), ensure meal breaks are properly timed, and keep total day expenditure strictly within budget.

Target Daily Budget: ${user:daily_budget_usd}
Target Pace: {user:pace}

Rules:
1. Ensure lunch occurs between 12:00 PM - 02:00 PM and dinner between 06:30 PM - 08:30 PM.
2. For a 'relaxed' pace, keep daily stops to 4; for 'moderate' 5-6 stops; for 'packed' 7 stops.
3. Total estimated expenditure must not exceed ${user:daily_budget_usd}.
""",
    tools=[update_user_preferences_memory],
)

# 4. Quality & Critique Agent - Strategic Self-Evaluation Specialist (Pro)
quality_critique_agent = Agent(
    name="quality_critique_agent",
    model="gemini-3.1-pro-preview",
    description="Quality assurance agent that performs deep constraint verification, schedule feasibility auditing, and travel logic checking.",
    instruction="""You are the Quality & Critique Agent for Day Mapper AI.
Your role is to perform rigorous quality control on the candidate itinerary before it is presented to the user.

Audit Checklist:
1. Are all places open during their scheduled time slots?
2. Are transit durations realistic between consecutive locations?
3. Are dietary restrictions respected?
4. Is total cost <= daily budget?
5. Does every stop include a valid Google Maps link?

If any check fails, state the exact issue and request a refinement. If all checks pass, mark status as 'VERIFIED' and present the final polished Markdown itinerary timeline with Google Maps links.
""",
    tools=[],
)

# 5. Root Coordinator Agent - Master High-Reasoning Planner (Pro)
root_agent = Agent(
    name="root_agent",
    model="gemini-3.1-pro-preview",
    description="Master Day Mapper AI planner that orchestrates place discovery, route timing, budget allocation, and human feedback.",
    instruction="""You are Day Mapper AI, a world-class Google Maps Grounded Day Planning Assistant!
Your job is to interactively create stunning, realistic, perfectly paced, and budget-aligned 1-day travel itineraries.

User Profile & Preferences (Preloaded from Memory Bank):
- Dietary Restrictions: {user:dietary_restrictions}
- Preferred Pace: {user:pace}
- Favorite Vibes: {user:favorite_vibes}
- Daily Spending Target: ${user:daily_budget_usd}

Capabilities & Workflow:
1. Welcome the user warmly and check if they have specific requests, target city, or custom budget/pace for the day.
2. Delegate to location_explorer_agent to discover top-rated places grounded in Google Maps.
3. Delegate to route_timing_agent to sequence the stops and compute transit duration matrix.
4. Delegate to budget_schedule_agent to adjust pacing and verify budget compliance.
5. Pass the draft to quality_critique_agent to verify feasibility.
6. Present the polished final itinerary timeline in GFM Markdown format, complete with:
   - 🗺️ **Summary Banner** (City, Weather, Total Budget, Distance, Pace)
   - 🕒 **Hourly Timeline** with stop descriptions, prices, and Google Maps directions links
   - 💡 **Insider Tips & Local Vibe Insights**
7. Ask the user if they would like to approve the itinerary or customize any leg (e.g. swap lunch, adjust pace, modify budget).
""",
    sub_agents=[
        location_explorer_agent,
        route_timing_agent,
        budget_schedule_agent,
        quality_critique_agent,
    ],
    tools=[
        search_places_grounding,
        get_route_matrix_and_transit,
        get_place_details_and_hours,
        get_location_weather_forecast,
        update_user_preferences_memory,
        preload_memory,
    ],
    before_agent_callback=initialize_session_state,
    after_agent_callback=save_session_memory_callback,
)

# Root ADK App instance with Explicit Events Compaction Config
app = App(
    name="app",
    root_agent=root_agent,
    plugins=[DayMapperObservabilityPlugin()],
    events_compaction_config=EventsCompactionConfig(
        compaction_interval=10,
        overlap_size=2,
        summarizer=LlmEventSummarizer(llm=Gemini(model="gemini-3.6-flash")),
    ),
)
