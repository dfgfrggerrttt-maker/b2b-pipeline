"""Email providers package"""

from app.providers.email.base_provider import BaseEmailProvider, EmailSendResult
from app.providers.email.mock_provider import MockEmailProvider
from app.providers.email.smtp_provider import SMTPProvider
from app.providers.email.registry import EmailProviderRegistry

__all__ = [
    "BaseEmailProvider", "EmailSendResult",
    "MockEmailProvider", "SMTPProvider",
    "EmailProviderRegistry"
]
