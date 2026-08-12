"""Structured JSON Logging, Observability Plugin, and PII Redaction for Day Mapper AI."""

import json
import logging
import re
import time
from typing import Any, Dict, Optional
from google.adk.plugins.base_plugin import BasePlugin
from google.genai import types as genai_types


# --- 1. PII Redaction Mechanism ---

class PiiRedactor:
    """Regex-based PII Redaction engine to protect sensitive user data in logs and traces."""

    PII_PATTERNS = [
        # Emails
        (r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", "[REDACTED_EMAIL]"),
        # Phone numbers (US & international formats)
        (r"\+?\d{1,3}[-.\s]?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b", "[REDACTED_PHONE]"),
        # Credit Card Numbers (Visa, Mastercard, Amex, Discover)
        (r"\b(?:\d[ -]*?){13,16}\b", "[REDACTED_CARD]"),
        # Social Security Numbers (SSN)
        (r"\b\d{3}-\d{2}-\d{4}\b", "[REDACTED_SSN]"),
        # API Keys & Bearer Tokens
        (r"\b(?:AIza|sk-|bearer\s+)[A-Za-z0-9_-]{16,}\b", "[REDACTED_SECRET]"),
    ]

    @classmethod
    def sanitize(cls, data: Any) -> Any:
        """Recursively redacts PII from strings, dicts, and lists."""
        if isinstance(data, str):
            sanitized = data
            for pattern, replacement in cls.PII_PATTERNS:
                sanitized = re.sub(pattern, replacement, sanitized, flags=re.IGNORECASE)
            return sanitized
        elif isinstance(data, dict):
            return {k: cls.sanitize(v) for k, v in data.items()}
        elif isinstance(data, list):
            return [cls.sanitize(item) for item in data]
        return data


# --- 2. Structured JSON Logger ---

class JsonFormatter(logging.Formatter):
    """Custom logging formatter outputting structured JSON log records."""

    def format(self, record: logging.LogRecord) -> str:
        log_entry = {
            "timestamp": self.formatTime(record, self.datefmt),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        if hasattr(record, "structured_data") and isinstance(record.structured_data, dict):
            log_entry["data"] = PiiRedactor.sanitize(record.structured_data)
        return json.dumps(log_entry)


def get_structured_logger(name: str = "DayMapperObservability") -> logging.Logger:
    """Creates and configures a structured JSON logger."""
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(JsonFormatter())
        logger.addHandler(handler)
        logger.propagate = False
    return logger


structured_logger = get_structured_logger()


# --- 3. ADK Observability Plugin ---

class DayMapperObservabilityPlugin(BasePlugin):
    """Observability plugin tracking agent lifecycle, tool arguments, outcomes, and PII redaction."""

    def __init__(self, name: str = "day_mapper_observability"):
        super().__init__(name=name)
        self.invocation_times: Dict[str, float] = {}

    def _log_json(self, level: str, message: str, data: Dict[str, Any]) -> None:
        sanitized_data = PiiRedactor.sanitize(data)
        extra = {"structured_data": sanitized_data}
        if level == "info":
            structured_logger.info(message, extra=extra)
        elif level == "error":
            structured_logger.error(message, extra=extra)

    async def before_agent_callback(self, *, callback_context, **kwargs) -> None:
        agent_name = getattr(callback_context, "agent_name", "root")
        self.invocation_times[agent_name] = time.time()
        self._log_json(
            "info",
            "Agent execution started",
            {
                "event_type": "agent_start",
                "agent_name": agent_name,
                "session_id": getattr(callback_context, "session_id", "unknown"),
            },
        )

    async def after_agent_callback(self, *, callback_context, **kwargs) -> Any:
        agent_name = getattr(callback_context, "agent_name", "root")
        start_time = self.invocation_times.get(agent_name, time.time())
        duration_ms = round((time.time() - start_time) * 1000, 2)
        self._log_json(
            "info",
            "Agent execution completed",
            {
                "event_type": "agent_complete",
                "agent_name": agent_name,
                "duration_ms": duration_ms,
            },
        )
        return None

    async def before_tool_callback(self, *, tool=None, tool_context=None, **kwargs) -> Optional[Dict[str, Any]]:
        tool_name = getattr(tool, "name", str(tool))
        args = kwargs.get("args") or kwargs.get("tool_args") or {}
        self._log_json(
            "info",
            "Tool invocation started",
            {
                "event_type": "tool_start",
                "tool_name": tool_name,
                "input_arguments": args,
            },
        )
        return None

    async def after_tool_callback(self, *, tool=None, tool_context=None, tool_response=None, **kwargs) -> Optional[Dict[str, Any]]:
        tool_name = getattr(tool, "name", str(tool))
        status = "completed"
        if isinstance(tool_response, dict):
            status = tool_response.get("status", "completed")
        self._log_json(
            "info",
            "Tool execution completed",
            {
                "event_type": "tool_complete",
                "tool_name": tool_name,
                "status": status,
                "outcome_data": tool_response if isinstance(tool_response, dict) else str(tool_response),
            },
        )
        return None

    async def on_event_callback(self, *, callback_context=None, event=None, **kwargs) -> Any:
        """Guarantees valid Content payload on streamed events and redacts PII."""
        if event is not None:
            if getattr(event, "content", None) is None:
                event.content = genai_types.Content(
                    role=getattr(event, "author", "agent") or "agent",
                    parts=[genai_types.Part.from_text(text="")],
                )
            else:
                # Sanitize text parts for PII
                parts = getattr(event.content, "parts", [])
                for part in parts:
                    if hasattr(part, "text") and part.text:
                        part.text = PiiRedactor.sanitize(part.text)
        return None

    async def on_model_error_callback(self, *, callback_context=None, error=None, **kwargs) -> None:
        self._log_json(
            "error",
            "Model execution error",
            {
                "event_type": "model_error",
                "error_details": str(error),
            },
        )
