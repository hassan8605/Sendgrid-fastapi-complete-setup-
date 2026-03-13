from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import (
    Mail,
    Email,
    To,
    Content,
    Personalization,
)
from python_http_client.exceptions import HTTPError
from src.logging_config import setup_logging

logger = setup_logging("email_service.log", "EmailService")


class EmailServiceError(Exception):
    """Raised when SendGrid returns an error response."""
    def __init__(self, message: str, status_code: int = 500):
        super().__init__(message)
        self.status_code = status_code


class EmailService:
    """
    Wrapper around the SendGrid API client.

    Usage:
        service = EmailService(api_key="SG.xxx", from_email="you@example.com")
        service.send_email(to="user@example.com", subject="Hi", body="Hello!")
    """

    def __init__(self, api_key: str, from_email: str, from_name: str = ""):
        self.from_email = from_email
        self.from_name = from_name
        # SendGridAPIClient stores the key and provides .send()
        self._client = SendGridAPIClient(api_key=api_key)

    # ── Internal helper ───────────────────────────────────────────────────────

    def _get_from_address(self) -> Email:
        """Returns a SendGrid Email object for the sender."""
        return Email(email=self.from_email, name=self.from_name)

    # ── Public methods ────────────────────────────────────────────────────────

    def send_email(
        self,
        to: str,
        subject: str,
        body: str,
        is_html: bool = False,
        reply_to: str | None = None,
    ) -> dict:
        """
        Send a single email (plain text or HTML).

        Args:
            to:       Recipient email address
            subject:  Email subject line
            body:     Email body — plain text or HTML string
            is_html:  If True, body is sent as HTML; otherwise plain text
            reply_to: Optional reply-to email address

        Returns:
            dict with keys: success, status_code, message
        """
        # Build the Mail object — SendGrid's main data structure
        message = Mail(
            from_email=self._get_from_address(),
            to_emails=To(to),
            subject=subject,
        )

        # Add body content — choose the correct MIME type
        content_type = "text/html" if is_html else "text/plain"
        message.content = [Content(content_type, body)]

        # Optional: set a reply-to address
        if reply_to:
            message.reply_to = Email(reply_to)

        return self._send(message)

    def send_template_email(
        self,
        to: str,
        template_id: str,
        template_data: dict,
    ) -> dict:
        """
        Send an email using a SendGrid Dynamic Template.

        Dynamic templates let you design beautiful emails in the SendGrid
        dashboard and inject variables like {{first_name}} at send time.

        Args:
            to:            Recipient email address
            template_id:   The template ID from SendGrid (starts with d-)
            template_data: Dict of variables to fill into the template

        Returns:
            dict with keys: success, status_code, message
        """
        message = Mail(from_email=self._get_from_address(), to_emails=To(to))

        # Tell SendGrid which template to use
        message.template_id = template_id

        # Pass dynamic data — these replace {{variables}} in your template
        message.dynamic_template_data = template_data

        return self._send(message)

    def send_bulk_email(
        self,
        recipients: list[str],
        subject: str,
        body: str,
        is_html: bool = False,
    ) -> dict:
        """
        Send the same email to multiple recipients.

        Uses Personalizations — each recipient gets their own copy
        (they won't see each other's addresses in the To: field).

        Args:
            recipients: List of email addresses
            subject:    Email subject
            body:       Email body
            is_html:    Whether the body is HTML

        Returns:
            dict with keys: success, status_code, message, recipients
        """
        message = Mail(from_email=self._get_from_address())

        # Add a separate Personalization block for each recipient
        # This is important — it prevents recipients from seeing each other
        for email_address in recipients:
            personalization = Personalization()
            personalization.add_to(To(email_address))
            personalization.subject = subject
            message.add_personalization(personalization)

        content_type = "text/html" if is_html else "text/plain"
        message.content = [Content(content_type, body)]

        result = self._send(message)
        result["recipients"] = recipients
        return result

    # ── Private ───────────────────────────────────────────────────────────────

    def _send(self, message: Mail) -> dict:
        """
        Actually sends the email and handles errors.
        SendGrid returns HTTP 202 Accepted on success.
        """
        try:
            response = self._client.send(message)
            logger.info(
                "Email sent successfully. Status: %s", response.status_code
            )
            return {
                "success": True,
                "status_code": response.status_code,
                "message": "Email sent successfully",
            }

        except HTTPError as e:
            # SendGrid returned a 4xx or 5xx response
            logger.error("SendGrid API error: %s", e.body)
            raise EmailServiceError(
                message=f"SendGrid error: {e.body}",
                status_code=e.status_code,
            )

        except Exception as e:
            # Network error, wrong API key format, etc.
            logger.exception("Unexpected error sending email")
            raise EmailServiceError(
                message=f"Unexpected error: {str(e)}",
                status_code=500,
            )
