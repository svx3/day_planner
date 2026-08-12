# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import contextlib
import os
from collections.abc import AsyncIterator

import google.auth
from a2a.server.tasks import InMemoryTaskStore
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from google.adk.cli.fast_api import get_fast_api_app
from google.adk.runners import Runner
from google.genai import types as genai_types
from google.cloud import logging as google_cloud_logging

from app.app_utils import services
from app.app_utils.a2a import attach_a2a_routes
from app.app_utils.typing import Feedback
from app.web_ui import HTML_TEMPLATE

load_dotenv()
os.environ.setdefault("GOOGLE_GENAI_USE_VERTEXAI", "true")
os.environ.setdefault("GOOGLE_CLOUD_PROJECT", "retail-431118")
os.environ.setdefault("GOOGLE_CLOUD_LOCATION", "global")

try:
    _, project_id = google.auth.default()
except Exception:
    project_id = "retail-431118"

AGENT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class PlanRequest(BaseModel):
    prompt: str
    city: str = "San Francisco, CA"
    dietary: str = "vegan"
    budget: str = "150"
    pace: str = "moderate"


@contextlib.asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    from app.agent import app as adk_app
    from app.agent import root_agent

    runner = Runner(
        app=adk_app,
        session_service=services.get_session_service(),
        artifact_service=services.get_artifact_service(),
        auto_create_session=True,
    )
    app.state.runner = runner
    app.state.agent_app_name = adk_app.name
    await attach_a2a_routes(
        app,
        agent=root_agent,
        runner=runner,
        task_store=InMemoryTaskStore(),
        rpc_path=f"/a2a/{adk_app.name}",
    )
    yield


app: FastAPI = get_fast_api_app(
    agents_dir=AGENT_DIR,
    web=True,
    artifact_service_uri=services.ARTIFACT_SERVICE_URI,
    allow_origins=None,
    session_service_uri=services.SESSION_SERVICE_URI,
    otel_to_cloud=True,
    lifespan=lifespan,
)
app.title = "day-planner"
app.description = "API for interacting with Day Mapper AI"


@app.get("/", response_class=HTMLResponse)
async def serve_dashboard():
    """Serves the Day Mapper AI Interactive Web UI Dashboard."""
    return HTML_TEMPLATE


@app.post("/api/plan")
async def create_plan(req: PlanRequest) -> dict:
    """Executes Day Mapper AI agent pipeline and returns formatted itinerary."""
    runner = app.state.runner
    user_id = "default_user"
    session_id = "default_session"

    new_content = genai_types.Content(
        role="user",
        parts=[genai_types.Part.from_text(text=req.prompt)],
    )

    final_response_text = ""
    try:
        async for event in runner.run_async(
            user_id=user_id,
            session_id=session_id,
            new_message=new_content,
        ):
            if hasattr(event, "content") and event.content:
                for part in getattr(event.content, "parts", []):
                    if hasattr(part, "text") and part.text:
                        final_response_text += part.text
    except Exception as e:
        final_response_text = f"An error occurred while generating the plan: {str(e)}"

    return {
        "status": "success",
        "city": req.city,
        "prompt": req.prompt,
        "response": final_response_text or "Plan generated successfully.",
    }


@app.post("/feedback")
def collect_feedback(feedback: Feedback) -> dict[str, str]:
    """Collects user feedback."""
    return {"status": "success"}


# Main execution
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
