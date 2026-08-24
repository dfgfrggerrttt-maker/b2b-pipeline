"""Input sanitization utilities"""

import re
from typing import Optional, Any
from html import escape


def sanitize_string(value: Optional[str], max_length: int = 1000) -> Optional[str]:
    """Sanitize string input"""
    if value is None:
        return None
    if not isinstance(value, str):
        return None
    value = value.replace('\x00', '').strip()
    if len(value) > max_length:
        value = value[:max_length]
    return value


def sanitize_html(value: Optional[str]) -> Optional[str]:
    """Sanitize HTML input"""
    if value is None:
        return None
    return escape(value)


def sanitize_email(value: Optional[str]) -> Optional[str]:
    """Sanitize and validate email"""
    if value is None:
        return None
    value = value.strip().lower()
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(email_pattern, value):
        return None
    if len(value) > 255:
        return None
    return value


def sanitize_phone(value: Optional[str]) -> Optional[str]:
    """Sanitize phone number"""
    if value is None:
        return None
    value = re.sub(r'[^\d+]', '', value)
    if not re.match(r'^\+?\d{7,15}$', value):
        return None
    return value


def sanitize_url(value: Optional[str]) -> Optional[str]:
    """Sanitize URL"""
    if value is None:
        return None
    value = value.strip()
    if not value.startswith(('http://', 'https://')):
        value = 'https://' + value
    url_pattern = r'^https?://[^\s/$.?#].[^\s]*$'
    if not re.match(url_pattern, value):
        return None
    if len(value) > 2000:
        return None
    return value
