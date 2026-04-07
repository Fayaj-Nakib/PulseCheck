import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

load_dotenv()

SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
SMTP_USER = os.getenv("SMTP_USER")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
SMTP_FROM = os.getenv("SMTP_FROM")


def send_failure_alert(task_name: str, error_message: str, recipient: str):
    """recipient can be a single email or comma-separated list e.g. 'a@x.com,b@x.com'"""
    """Send a failure alert email when a task fails."""
    if not SMTP_USER or not SMTP_PASSWORD:
        print("[Email] SMTP credentials not configured — skipping alert")
        return

    subject = f"[Automation Alert] Task '{task_name}' failed"

    body = f"""
    <html>
    <body style="font-family: sans-serif; background: #0f172a; color: #e2e8f0; padding: 32px;">
        <div style="max-width: 520px; margin: auto; background: #1e293b; border-radius: 10px; padding: 28px; border: 1px solid #334155;">
            <h2 style="color: #f87171; margin-bottom: 8px;">Task Failed</h2>
            <p style="color: #94a3b8; margin-bottom: 24px;">Your automation task encountered an error.</p>

            <table style="width:100%; border-collapse: collapse;">
                <tr>
                    <td style="padding: 8px 0; color: #64748b; font-size: 13px;">Task</td>
                    <td style="padding: 8px 0; color: #f1f5f9; font-weight: 600;">{task_name}</td>
                </tr>
                <tr>
                    <td style="padding: 8px 0; color: #64748b; font-size: 13px;">Status</td>
                    <td style="padding: 8px 0; color: #f87171; font-weight: 600;">FAILED</td>
                </tr>
                <tr>
                    <td style="padding: 8px 0; color: #64748b; font-size: 13px;">Error</td>
                    <td style="padding: 8px 0; color: #fca5a5;">{error_message}</td>
                </tr>
            </table>

            <p style="margin-top: 24px; font-size: 12px; color: #475569;">
                Sent by Pulse Check
            </p>
        </div>
    </body>
    </html>
    """

    # Support comma-separated multiple recipients
    recipients = [r.strip() for r in recipient.split(",") if r.strip()]

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = SMTP_FROM
    msg["To"] = ", ".join(recipients)
    msg.attach(MIMEText(body, "html"))

    try:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.starttls()
            server.login(SMTP_USER, SMTP_PASSWORD)
            server.sendmail(SMTP_FROM, recipients, msg.as_string())
        print(f"[Email] Alert sent to {recipients} for task '{task_name}'")
    except Exception as e:
        print(f"[Email] Failed to send alert: {e}")
