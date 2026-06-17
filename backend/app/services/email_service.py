import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from app.config import settings


def send_email(
    to_email: str,
    subject: str,
    html_content: str,
):
    msg = MIMEMultipart()

    msg["From"] = settings.SMTP_EMAIL
    msg["To"] = to_email
    msg["Subject"] = subject

    msg.attach(
        MIMEText(
            html_content,
            "html"
        )
    )

    with smtplib.SMTP(
        settings.SMTP_HOST,
        settings.SMTP_PORT,
    ) as server:

        server.starttls()

        server.login(
            settings.SMTP_EMAIL,
            settings.SMTP_PASSWORD,
        )

        server.send_message(msg)


def send_verification_email(
    email: str,
    verification_url: str,
):
    send_email(
        email,
        "Verify your email",
        f"""
        <h2>Welcome to NeuroLearn AI</h2>

        <p>
            Click below to verify your email
        </p>

        <a href="{verification_url}">
            Verify Email
        </a>
        """,
    )


def send_password_reset_email(
    email: str,
    reset_url: str,
):
    send_email(
        email,
        "Reset Password",
        f"""
        <h2>Password Reset</h2>

        <p>
            Click below to reset your password
        </p>

        <a href="{reset_url}">
            Reset Password
        </a>
        """,
    )

def send_welcome_email(
    email: str,
    name: str,
):
    send_email(
        email,
        "Welcome to NeuroLearn AI",
        f"""
        <html>
        <body>
            <h2>Welcome {name}!</h2>

            <p>
                Your email has been verified successfully.
            </p>

            <p>
                Welcome to NeuroLearn AI.
            </p>

            <p>
                You can now access all platform features.
            </p>
        </body>
        </html>
        """
    )