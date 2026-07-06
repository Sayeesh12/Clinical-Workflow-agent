import logging
import uuid

from fastapi import APIRouter
from fastapi import HTTPException
from langchain_core.messages import AIMessage
from langchain_core.messages import HumanMessage
from langgraph.types import Command

from app.graph.builder import graph
from app.graph.interrupts import APPROVAL_APPROVED
from app.graph.interrupts import APPROVAL_REJECTED
from app.schemas.chat import ChatRequest
from app.schemas.chat import ChatResponse
from app.schemas.chat import PendingApproval

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/chat", tags=["chat"])


def _extract_interrupt(state_snapshot) -> PendingApproval | None:
    if not state_snapshot.tasks:
        return None

    for task in state_snapshot.tasks:
        if not task.interrupts:
            continue
        value = task.interrupts[0].value
        if isinstance(value, dict):
            return PendingApproval(
                type=value.get("type", "unknown"),
                message=value.get("message", "Approval required."),
                payload=value.get("payload", {}),
            )
    return None


def _normalize_message_content(content: object) -> str | None:
    if isinstance(content, str):
        text = content.strip()
        return text or None

    if isinstance(content, list):
        parts: list[str] = []
        for block in content:
            if isinstance(block, str):
                parts.append(block)
            elif isinstance(block, dict):
                text = block.get("text")
                if isinstance(text, str):
                    parts.append(text)
        combined = "".join(parts).strip()
        return combined or None

    return None


def _extract_response(messages: list) -> str | None:
    for message in reversed(messages):
        if not isinstance(message, AIMessage):
            continue

        text = _normalize_message_content(message.content)
        if text:
            return text

        if message.tool_calls:
            continue

    return None

@router.post("", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    thread_id = request.thread_id or str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}

    try:
        if request.approval_response is not None:
            if request.approval_response not in (
                APPROVAL_APPROVED,
                APPROVAL_REJECTED,
            ):
                raise HTTPException(
                    status_code=400,
                    detail="approval_response must be 'approved' or 'rejected'.",
                )
            graph_input = Command(resume=request.approval_response)
        elif request.message:
            graph_input = {"messages": [HumanMessage(content=request.message)]}
        else:
            raise HTTPException(
                status_code=400,
                detail="Provide a 'message', or 'approval_response' to resume.",
            )

        result = graph.invoke(graph_input, config)
        state_snapshot = graph.get_state(config)
        messages = state_snapshot.values.get("messages", result.get("messages", []))
        response_text = _extract_response(messages)

        if response_text is None:
            logger.warning(
                "No AI text response found for thread_id=%s after %d messages",
                thread_id,
                len(messages),
            )

        pending = _extract_interrupt(state_snapshot)
        if pending or state_snapshot.next:
            return ChatResponse(
                thread_id=thread_id,
                response=response_text,
                requires_approval=True,
                pending_approval=pending,
            )

        return ChatResponse(
            thread_id=thread_id,
            response=response_text,
        )
    except HTTPException:
        raise
    except Exception:
        logger.exception("Chat request failed for thread_id=%s", thread_id)
        raise HTTPException(
            status_code=500,
            detail="An internal error occurred. Please try again.",
        )
