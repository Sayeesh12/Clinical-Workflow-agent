import uuid

from pydantic import BaseModel
from pydantic import Field


class ChatRequest(BaseModel):
    message: str | None = Field(
        default=None,
        description="Doctor message. Required for normal chat.",
        json_schema_extra={"examples": ["What is Rahul's date of birth?"]},
    )
    thread_id: str | None = Field(
        default=None,
        description="Conversation ID for memory. Omit to start a new session.",
    )
    approval_response: str | None = Field(
        default=None,
        description="Only when approving an action: 'approved' or 'rejected'.",
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {"message": "What is Rahul's date of birth?"},
                {
                    "thread_id": "doctor-session-1",
                    "message": "Use patient ID 1",
                },
                {
                    "thread_id": "doctor-session-1",
                    "approval_response": "approved",
                },
            ]
        }
    }

class PendingApproval(BaseModel):
    type: str
    message: str
    payload: dict


class ChatResponse(BaseModel):
    thread_id: str
    response: str | None = None
    requires_approval: bool = False
    pending_approval: PendingApproval | None = None
