
import os
import smtplib
from email.message import EmailMessage

from fastapi import APIRouter, HTTPException, Request
from app.models.contact import ContactRequest
from app.services.rate_limiter import limiter

router = APIRouter(
    prefix="/contact",
    tags=["Contact"]
)


@router.post("/")
@limiter.limit("5/minute")
def submit_contact(request: Request, contact: ContactRequest):
    smtp_server = os.getenv("SMTP_SERVER")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    smtp_username = os.getenv("SMTP_USERNAME")
    smtp_password = os.getenv("SMTP_PASSWORD")
    recipient = os.getenv("SMTP_TO_EMAIL")

    if not all([
        smtp_server,
        smtp_username,
        smtp_password,
        recipient
    ]):
        raise HTTPException(
            status_code=500,
            detail="Email service is not configured."
        )

    email = EmailMessage()
    email["Subject"] = f"Portfolio Contact: {contact.name}"
    email["From"] = smtp_username
    email["To"] = recipient
    email["Reply-To"] = contact.email

    email.set_content(
        f"""
You have received a new message from your portfolio website.

Name: {contact.name}
Email: {contact.email}

Message:
{contact.message}
"""
    )

    try:
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(smtp_username, smtp_password)
            server.send_message(email)

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to send your message. Please try again later."
        )

    return {
        "success": True,
        "message": "Your message was sent successfully."
    }
