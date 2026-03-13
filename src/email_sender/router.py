from src.logging_config import setup_logging
from fastapi import APIRouter, Depends, HTTPException, status

from src.email_sender.utils import get_email_service
from src.email_sender.schemas import (
    BulkEmailRequest,
    EmailResponse,
    SendEmailRequest,
    SendTemplateEmailRequest,
)
from src.email_sender.service import EmailService, EmailServiceError
from src.response import BuildJSONResponses
logger=setup_logging("router.log", "Router")



router = APIRouter(prefix="/api/email", tags=["Email"])


# ── POST /api/email/send ──────────────────────────────────────────────────────

@router.post(
    "/send",
    response_model=EmailResponse,
    status_code=status.HTTP_200_OK,
    summary="Send a single email",
    description="Send a plain text or HTML email to a single recipient.",
)
def send_email(
    request: SendEmailRequest,
    service: EmailService = Depends(get_email_service),  # injected automatically
) -> EmailResponse:
    """
    Send one email.

    - **to**: recipient email address
    - **subject**: email subject line
    - **body**: email body (plain text or HTML)
    - **is_html**: set to true if body contains HTML
    - **reply_to**: optional reply-to address
    """
    try:
        result = service.send_email(
            to=request.to,
            subject=request.subject,
            body=request.body,
            is_html=request.is_html,
            reply_to=request.reply_to,
        )
        res={
            "success":result["success"],
            "message":result["message"],
            "status_code":result["status_code"],
            "recipients":[request.to]
        }
        return BuildJSONResponses.success_response(message="Email Sent",data=res)

    except EmailServiceError as e:
        return BuildJSONResponses.raise_exception(message="Email Not Sent")


# ── POST /api/email/send-template ────────────────────────────────────────────

@router.post(
    "/send-template",
    response_model=EmailResponse,
    status_code=status.HTTP_200_OK,
    summary="Send email using a SendGrid dynamic template",
    description=(
        "Send an email using a pre-built SendGrid dynamic template. "
        "Create templates at: https://mc.sendgrid.com/dynamic-templates"
    ),
)
def send_template_email(
    request: SendTemplateEmailRequest,
    service: EmailService = Depends(get_email_service),
) -> EmailResponse:
    """
    Send an email using a SendGrid dynamic template.

    - **to**: recipient email address
    - **template_id**: your SendGrid template ID (starts with d-)
    - **template_data**: variables to inject into the template
    """
    try:
        result = service.send_template_email(
            to=request.to,
            template_id=request.template_id,
            template_data=request.template_data,
        )
        res={
            "success":result["success"],
            "message":result["message"],
            "status_code":result["status_code"],
            "recipients":[request.to]
        }
        return BuildJSONResponses.success_response(message="Email Sent",data=res)

    except EmailServiceError as e:
        return BuildJSONResponses.raise_exception(message="Email Not Sent")


# ── POST /api/email/send-bulk ─────────────────────────────────────────────────

@router.post(
    "/send-bulk",
    response_model=EmailResponse,
    status_code=status.HTTP_200_OK,
    summary="Send email to multiple recipients",
    description="Send the same email to a list of recipients (max 100 per request).",
)
def send_bulk_email(
    request: BulkEmailRequest,
    service: EmailService = Depends(get_email_service),
) -> EmailResponse:
    """
    Send one email to many recipients.

    - **to**: list of recipient email addresses (max 100)
    - **subject**: email subject line
    - **body**: email body content
    - **is_html**: set to true if body contains HTML
    """
    try:
        result = service.send_bulk_email(
            recipients=request.to,
            subject=request.subject,
            body=request.body,
            is_html=request.is_html,
        )
        res={
            "success":result["success"],
            "message":result["message"],
            "status_code":result["status_code"],
            "recipients":request.to
        }
        return BuildJSONResponses.success_response(message="Email Sent",data=res)

    except EmailServiceError as e:
        return BuildJSONResponses.raise_exception(message="Email Not Sent")
