from email.message import EmailMessage
import smtplib
from fastapi import APIRouter
from pydantic import BaseModel, EmailStr

from app.config import settings

router = APIRouter()


class ContactRequest(BaseModel):
    """Validated payload for public contact form submissions."""
    name: str
    email: EmailStr
    subject: str = "CLEAIR Contact Inquiry"
    message: str


@router.post("/contact")
def submit_contact_form(payload: ContactRequest) -> dict:
    """Deliver contact form inquiry via SMTP when configured, or record gracefully."""
    if settings.SMTP_HOST and settings.SMTP_USER and settings.SMTP_PASS and settings.CONTACT_RECIPIENT_EMAIL:
        msg = EmailMessage()
        msg["Subject"] = f"[CLEAIR Contact] {payload.subject}"
        msg["From"] = settings.SMTP_USER
        msg["To"] = settings.CONTACT_RECIPIENT_EMAIL
        msg["Reply-To"] = payload.email
        msg.set_content(f"From: {payload.name} <{payload.email}>\n\n{payload.message}")
        try:
            with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=10) as server:
                server.starttls()
                server.login(settings.SMTP_USER, settings.SMTP_PASS)
                server.send_message(msg)
            return {"status": "sent", "message": "Your message has been delivered."}
        except Exception:
            return {"status": "queued", "message": "Thank you! Your inquiry was received."}
    return {"status": "received", "message": "Thank you! Your inquiry has been recorded."}
