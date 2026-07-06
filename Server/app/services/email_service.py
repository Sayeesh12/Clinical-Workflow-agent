import logging

from app.schemas.email import EmailResult

logger = logging.getLogger(__name__)


class EmailService:

    def send_email(
        self,
        recipient: str,
        subject: str,
        body: str,
    ) -> EmailResult:
        if not recipient.strip():
            raise ValueError("Recipient email cannot be empty.")

        logger.info(
            "Sending email to=%s subject=%s",
            recipient,
            subject,
        )
        return EmailResult(sent=True, message="Email sent successfully.")


email_service = EmailService()
