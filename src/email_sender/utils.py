from functools import lru_cache
from src.settings import settings
from src.email_sender.service import EmailService


@lru_cache(maxsize=1)
def get_email_service() -> EmailService:
    """
    Returns a single shared EmailService instance (cached after first call).
    lru_cache ensures we only build the SendGrid client once per app lifetime.
    """
    return EmailService(
        api_key=settings.SENDGRID_API_KEY,
        from_email=settings.FROM_EMAIL,
        from_name=settings.FROM_NAME,
    )
