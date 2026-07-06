from langchain_core.tools import tool

from app.graph.interrupts import request_approval
from app.schemas.email import EmailResult
from app.services.email_service import email_service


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

    result = email_service.send_email(recipient, subject, body)
    return result.model_dump(mode="json")
