import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

load_dotenv()

SENDER = os.getenv("EMAIL_SENDER")
APP_PASSWORD = os.getenv("EMAIL_APP_PASSWORD")
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL")


def _send(to_email, subject, body):
    """Send one email. Returns (True, '') on success, (False, error) on failure."""
    if not SENDER or not APP_PASSWORD:
        return False, "Email settings not found in .env file."

    msg = MIMEMultipart()
    msg["From"] = SENDER
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain", "utf-8"))

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=15) as server:
            server.login(SENDER, APP_PASSWORD)
            server.sendmail(SENDER, to_email, msg.as_string())
        return True, ""
    except Exception as e:
        print(f"[Email error] to={to_email}: {e}")
        return False, str(e)


def send_user_confirmation(name, email, interest):
    subject = "Codenixia: We have received your application"
    body = (
        f"Hello {name},\n\n"
        f"Thank you for your interest in Codenixia.\n"
        f"We have received your details (Interest: {interest}). "
        f"Our team will get in touch with you shortly.\n\n"
        f"Regards,\nCodenixia Team\nwww.codenixia.com"
    )
    return _send(email, subject, body)


def send_admin_notification(name, email, phone, interest, message):
    if not ADMIN_EMAIL:
        return False, "ADMIN_EMAIL not found in .env file."
    subject = f"New Lead: {name}"
    body = (
        f"A new lead has been submitted.\n\n"
        f"Name: {name}\n"
        f"Email: {email}\n"
        f"Phone: {phone or '-'}\n"
        f"Interest: {interest}\n"
        f"Message: {message or '-'}\n"
    )
    return _send(ADMIN_EMAIL, subject, body)