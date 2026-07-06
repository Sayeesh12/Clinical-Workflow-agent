import json
import logging
from typing import Annotated
from typing import Any

from langchain_core.messages import ToolMessage
from langgraph.graph import add_messages
from typing_extensions import TypedDict

logger = logging.getLogger(__name__)


def merge_context(
    existing: dict[str, Any],
    update: dict[str, Any],
) -> dict[str, Any]:
    merged = dict(existing)
    merged.update(update)
    return merged


class AgentState(TypedDict):
    messages: Annotated[list, add_messages]
    context: Annotated[dict[str, Any], merge_context]


def extract_context_from_tool_result(
  tool_name: str,
  content: str | dict,
) -> dict[str, Any]:
    try:
        data = json.loads(content) if isinstance(content, str) else content
    except json.JSONDecodeError:
        return {}

    if tool_name == "search_patient":
        patients = data.get("patients", [])
        if len(patients) == 1:
            return {"selected_patient": patients[0]}
        if patients:
            return {"patient_candidates": patients}

    if tool_name == "get_prescription" and data.get("found"):
        return {"latest_prescription": data.get("prescription")}

    if tool_name == "schedule_appointment" and data.get("scheduled"):
        return {"selected_appointment": data.get("appointment")}

    return {}


def update_context_from_tools(state: AgentState) -> dict[str, Any]:
    context_update: dict[str, Any] = {}

    for message in reversed(state["messages"]):
        if not isinstance(message, ToolMessage):
            break
        update = extract_context_from_tool_result(message.name, message.content)
        context_update.update(update)

    if context_update:
        logger.debug("Context updated: %s", list(context_update.keys()))

    return {"context": context_update}
