from langgraph.types import interrupt

APPROVAL_APPROVED = "approved"
APPROVAL_REJECTED = "rejected"

SENSITIVE_ACTIONS = frozenset({"send_email", "schedule_appointment"})


def request_approval(
    action_type: str,
    message: str,
    payload: dict,
) -> str:
    return interrupt(
        {
            "type": action_type,
            "message": message,
            "payload": payload,
        }
    )
