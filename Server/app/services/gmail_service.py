"""Gmail Service implementing email delivery via official Gmail API."""

import base64
from email.mime.text import MIMEText
import logging
from typing import Optional

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from app.core.config import settings
from app.schemas.email import EmailResult

logger = logging.getLogger(__name__)

GMAIL_SCOPES = ["https://www.googleapis.com/auth/gmail.send"]


class GmailService:
    """Service to send emails using Gmail API."""

    def __init__(self):
        self.client_id = settings.google_client_id
        self.client_secret = settings.google_client_secret
        self.refresh_token = settings.gmail_refresh_token
        self._service = None

    def is_configured(self) -> bool:
        """Check if Gmail API OAuth credentials are configured."""
        return bool(self.client_id and self.client_secret and self.refresh_token)

    def _get_gmail_service(self):
        """Lazy load and authenticate Gmail API service client."""
        if self._service is None:
            if not self.is_configured():
                return None

            credentials = Credentials(
                token=None,
                refresh_token=self.refresh_token,
                token_uri="https://oauth2.googleapis.com/token",
                client_id=self.client_id,
                client_secret=self.client_secret,
                scopes=GMAIL_SCOPES,
            )

            # Refresh token if expired
            if credentials.expired or not credentials.valid:
                credentials.refresh(Request())

            self._service = build("gmail", "v1", credentials=credentials)

        return self._service

    def send_email(self, recipient: str, subject: str, body: str) -> EmailResult:
        """Send an email using Gmail API.

        Args:
            recipient: Target recipient email address.
            subject: Subject line of the email.
            body: Body text of the email.

        Returns:
            EmailResult: Operation result with sent status and message.
        """
        if not recipient.strip():
            raise ValueError("Recipient email cannot be empty.")

        if not self.is_configured():
            logger.warning(
                "Gmail API credentials not fully configured. Simulating email send to '%s'.",
                recipient,
            )
            logger.info("SIMULATED EMAIL -> To: %s | Subject: %s | Body: %s", recipient, subject, body)
            return EmailResult(sent=True, message="Email sent successfully (simulated mode).")

        try:
            mime_message = MIMEText(body)
            mime_message["to"] = recipient
            mime_message["subject"] = subject

            raw_message = base64.urlsafe_b64encode(mime_message.as_bytes()).decode()
            service = self._get_gmail_service()

            if service is None:
                return EmailResult(sent=False, message="Failed to initialize Gmail API service.")

            sent_message = (
                service.users()
                .messages()
                .send(userId="me", body={"raw": raw_message})
                .execute()
            )

            message_id = sent_message.get("id", "unknown")
            logger.info("Successfully sent email via Gmail API to '%s' (Message ID: %s)", recipient, message_id)
            return EmailResult(sent=True, message=f"Email sent successfully via Gmail API (ID: {message_id}).")

        except HttpError as error:
            logger.error("HttpError sending email via Gmail API to '%s': %s", recipient, error)
            return EmailResult(sent=False, message=f"Gmail API error: {error}")
        except Exception as exc:
            logger.exception("Unexpected error sending email via Gmail API to '%s': %s", recipient, exc)
            return EmailResult(sent=False, message=f"Error: {exc}")


gmail_service = GmailService()
