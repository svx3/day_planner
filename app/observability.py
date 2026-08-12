"""Observability and Tracing Plugin for Day Mapper AI."""

import logging
import time
from typing import Any, Dict, Optional
from google.adk.plugins.base_plugin import BasePlugin
from google.genai import types as genai_types

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("DayMapperObservability")


class DayMapperObservabilityPlugin(BasePlugin):
    """Plugin tracking latency, tool executions, and agent decision events."""

    def __init__(self, name: str = "day_mapper_observability"):
        super().__init__(name=name)
        self.invocation_times: Dict[str, float] = {}

    async def before_agent_callback(self, *, callback_context, **kwargs) -> None:
        agent_name = getattr(callback_context, "agent_name", "root")
        logger.info(f"🟢 [Agent Start] Executing agent: {agent_name}")
        self.invocation_times[agent_name] = time.time()

    async def after_agent_callback(self, *, callback_context, **kwargs) -> Any:
        agent_name = getattr(callback_context, "agent_name", "root")
        start_time = self.invocation_times.get(agent_name, time.time())
        duration = round((time.time() - start_time) * 1000, 2)
        logger.info(f"🏁 [Agent Complete] {agent_name} finished in {duration}ms")
        return None

    async def before_tool_callback(self, *, tool=None, tool_context=None, **kwargs) -> Optional[Dict[str, Any]]:
        tool_name = getattr(tool, "name", str(tool))
        logger.info(f"🛠️ [Tool Invocation] {tool_name} called")
        return None

    async def after_tool_callback(self, *, tool=None, tool_context=None, tool_response=None, **kwargs) -> Optional[Dict[str, Any]]:
        tool_name = getattr(tool, "name", str(tool))
        logger.info(f"✅ [Tool Result] {tool_name} completed")
        return None

    async def on_event_callback(self, *, callback_context=None, event=None, **kwargs) -> Any:
        """Ensures all streamed events carry valid Content payload for telemetry and eval serialization."""
        if event is not None and getattr(event, "content", None) is None:
            event.content = genai_types.Content(
                role=getattr(event, "author", "agent") or "agent",
                parts=[genai_types.Part.from_text(text="")],
            )
        return None

    async def on_model_error_callback(self, *, callback_context=None, error=None, **kwargs) -> None:
        logger.error(f"❌ [Model Error] {error}")
