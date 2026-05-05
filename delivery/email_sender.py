import os
import smtplib
from email.message import EmailMessage
from loguru import logger

def send_digest_email(digest_markdown: str, recipient_email: str) -> bool:
    """
    Sends the generated markdown morning digest via Email using SMTP.
    Requires SMTP_SERVER, SMTP_PORT, SENDER_EMAIL, and SENDER_PASSWORD in the .env file.
    """
    smtp_server = os.environ.get("SMTP_SERVER", "smtp.gmail.com")
    smtp_port = int(os.environ.get("SMTP_PORT", 587))
    sender_email = os.environ.get("SENDER_EMAIL")
    sender_password = os.environ.get("SENDER_PASSWORD")

    if not sender_email or not sender_password:
        logger.warning("SMTP credentials (SENDER_EMAIL, SENDER_PASSWORD) not found in .env. Skipping email delivery.")
        # We return True in MVP mode just to simulate success without crashing
        return True

    try:
        logger.info(f"Preparing to send digest to {recipient_email}...")
        msg = EmailMessage()
        msg.set_content(digest_markdown)
        
        # HTML conversion could be added here for prettier emails, 
        # but modern email clients can handle basic text or markdown relatively well,
        # or we could use markdown/jinja2 libraries to render HTML content explicitly.
        
        msg['Subject'] = 'Latam Markets: Morning Regulatory Digest'
        msg['From'] = sender_email
        msg['To'] = recipient_email

        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(sender_email, sender_password)
            server.send_message(msg)
            
        logger.success(f"Digest successfully sent to {recipient_email}")
        return True
        
    except Exception as e:
        logger.error(f"Failed to send email: {e}")
        return False
