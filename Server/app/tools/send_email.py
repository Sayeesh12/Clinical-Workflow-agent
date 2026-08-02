from langchain_core.tools import tool

from app.graph.interrupts import request_approval
from app.mcp.client import mcp_client
from app.schemas.email import EmailResult


@tool
def send_email(recipient: str, subject: str, body: str) -> dict:
    """Send an email. Requires human approval before execution."""
    approval = request_approval(
        action_type="send_email",
        message="Approve sending this email?",
        payload={
            "recipient": recipient,
            "subject": subject,
            "body": body,
        },
    )

    if approval != "approved":
        return EmailResult(
            sent=False,
            message="Email was cancelled.",
        ).model_dump(mode="json")

    return mcp_client.call_tool(
        "communication",
        "send_email",
        {
            "recipient": recipient,
            "subject": subject,
            "body": body,
        },
    )
