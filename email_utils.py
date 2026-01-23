import aiosmtplib
from email.message import EmailMessage
import os

async def send_email(to, subject, body):
    message = EmailMessage()
    message["From"] = os.getenv("EMAIL_USER")
    message["To"] = to
    message["Subject"] = subject
    message.set_content(body)

    await aiosmtplib.send(
        message,
        hostname=os.getenv("EMAIL_HOST"),
        port=int(os.getenv("EMAIL_PORT")),
        start_tls=True,
        username=os.getenv("EMAIL_USER"),
        password=os.getenv("EMAIL_PASS")
    )
