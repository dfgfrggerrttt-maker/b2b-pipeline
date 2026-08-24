"""SMTP email provider"""

from typing import Dict, Any, Optional
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from app.providers.email.base_provider import BaseEmailProvider, EmailSendResult
from app.core.logging import get_logger

logger = get_logger(__name__)


class SMTPProvider(BaseEmailProvider):
    """SMTP email provider"""
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(config)
        self.name = "smtp"
    
    def validate_config(self) -> bool:
        required = ['smtp_host', 'smtp_port', 'smtp_username', 'smtp_password']
        return all(self.config.get(key) for key in required)
    
    def send_email(
        self, to_email: str, subject: str, body: str,
        from_name: Optional[str] = None, from_email: Optional[str] = None,
        reply_to: Optional[str] = None
    ) -> EmailSendResult:
        """Send email via SMTP"""
        try:
            host = self.config.get('smtp_host')
            port = int(self.config.get('smtp_port', 587))
            username = self.config.get('smtp_username')
            password = self.config.get('smtp_password')
            
            from_email = from_email or username
            from_display = f"{from_name} <{from_email}>" if from_name else from_email
            
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = from_display
            msg['To'] = to_email
            if reply_to:
                msg['Reply-To'] = reply_to
            
            if '<html>' in body.lower():
                msg.attach(MIMEText(body, 'html'))
            else:
                msg.attach(MIMEText(body, 'plain'))
            
            with smtplib.SMTP(host, port) as server:
                server.starttls()
                server.login(username, password)
                server.send_message(msg)
            
            logger.info(f"Email sent to {to_email}: {subject}")
            return EmailSendResult(
                success=True,
                provider_message_id=f"smtp-{to_email}-{subject[:20]}"
            )
        except Exception as e:
            logger.error(f"Failed to send email: {str(e)}")
            return EmailSendResult(success=False, error=str(e))
    
    def get_provider_info(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "display_name": "SMTP Email Provider",
            "description": "Send emails via SMTP server",
            "is_mock": False
        }
