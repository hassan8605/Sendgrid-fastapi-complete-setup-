from typing import Optional
from pydantic import BaseModel, EmailStr, Field


# ── Request Models ────────────────────────────────────────────────────────────

class SendEmailRequest(BaseModel):
    """
    Body for POST /api/email/send
    EmailStr validates that the value looks like a real email address.
    """
    to: EmailStr = Field(..., description="Recipient email address")
    subject: str = Field(..., min_length=1, max_length=255, description="Email subject line")
    body: str = Field(..., min_length=1, description="Email body content")
    is_html: bool = Field(default=False, description="Set True if body contains HTML markup")
    reply_to: Optional[EmailStr] = Field(default=None, description="Optional reply-to address")

    model_config = {
        "json_schema_extra": {
            "example": {
                "to": "user@example.com",
                "subject": "Welcome to our platform!",
                "body": "<h1>Welcome!</h1><p>Thanks for signing up.</p>",
                "is_html": True,
                "reply_to": "support@yourdomain.com",
            }
        }
    }


class SendTemplateEmailRequest(BaseModel):
    """
    Body for POST /api/email/send-template
    Uses a pre-built template from your SendGrid dashboard.
    template_data maps to the {{variables}} in your template.
    """
    to: EmailStr = Field(..., description="Recipient email address")
    template_id: str = Field(..., description="SendGrid dynamic template ID (d-xxxxx)")
    template_data: dict = Field(
        default={},
        description="Key-value pairs that fill {{variables}} in your template",
    )

    model_config = {
        "json_schema_extra": {
            "example": {
                "to": "user@example.com",
                "template_id": "d-0a1b2c3d4e5f",
                "template_data": {
                    "first_name": "Ahmed",
                    "reset_link": "https://yourapp.com/reset?token=abc123",
                },
            }
        }
    }


class BulkEmailRequest(BaseModel):
    """
    Body for POST /api/email/send-bulk
    Sends the same email to a list of recipients.
    """
    to: list[EmailStr] = Field(..., min_length=1, max_length=100, description="List of recipient emails")
    subject: str = Field(..., min_length=1, max_length=255)
    body: str = Field(..., min_length=1)
    is_html: bool = Field(default=False)

    model_config = {
        "json_schema_extra": {
            "example": {
                "to": ["alice@example.com", "bob@example.com"],
                "subject": "Important announcement",
                "body": "Hello everyone! We have news to share.",
                "is_html": False,
            }
        }
    }


# ── Response Models ───────────────────────────────────────────────────────────

class EmailResponse(BaseModel):
    """Standard response returned by all email endpoints."""
    success: bool
    message: str
    status_code: Optional[int] = None   # HTTP status code from SendGrid
    recipients: Optional[list[str]] = None  # Who the email was sent to
