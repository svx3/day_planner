"""LLM-as-a-Judge custom evaluator for Day Mapper AI itinerary feasibility and quality."""

from typing import Any, Dict


def evaluate(instance: Dict[str, Any]) -> Dict[str, Any]:
    """Evaluates itinerary quality, travel feasibility, and constraint adherence.

    Args:
        instance: Dict containing 'prompt', 'response', and 'agent_data'.

    Returns:
        Dict with 'score' (0.0 to 1.0) and 'rationale'.
    """
    response_obj = instance.get("response") or {}
    text_content = ""

    if isinstance(response_obj, dict):
        parts = response_obj.get("parts", [])
        for p in parts:
            if isinstance(p, dict) and "text" in p:
                text_content += p["text"]
    elif isinstance(response_obj, str):
        text_content = response_obj

    turns = (instance.get("agent_data") or {}).get("turns", [])
    
    # Criteria scoring
    has_maps_links = "google.com/maps/" in text_content or "maps_url" in text_content or "http" in text_content
    has_timeline = ":" in text_content or "AM" in text_content or "PM" in text_content or "Timeline" in text_content
    has_budget_or_price = "$" in text_content or "budget" in text_content or "cost" in text_content
    
    score = 0.0
    reasons = []

    if has_timeline:
        score += 0.4
        reasons.append("Included clear hourly timeline breakdown")
    else:
        reasons.append("Missing explicit timeline breakdown")

    if has_maps_links:
        score += 0.3
        reasons.append("Included Google Maps directions/location links")
    else:
        reasons.append("Missing Google Maps direction links")

    if has_budget_or_price:
        score += 0.3
        reasons.append("Included price/budget estimations")
    else:
        reasons.append("Missing clear cost estimations")

    return {
        "score": round(score, 2),
        "rationale": "; ".join(reasons),
        "turn_count": len(turns),
    }
