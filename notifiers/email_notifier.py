import logging
import smtplib
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Dict, List

logger = logging.getLogger(__name__)

PLATFORM_COLOR = {
    "linkedin": "#0077b5",
    "indeed": "#2164f3",
    "glassdoor": "#0caa41",
    "boss.az": "#e63946",
    "ish.az": "#e63946",
    "xing.com": "#026466",
}


def send_email(jobs: List[Dict], config: dict):
    sender = config.get("sender_email", "")
    password = config.get("sender_password", "")
    recipient = config.get("recipient_email", sender)

    if not password or password == "YOUR_GMAIL_APP_PASSWORD":
        logger.warning("Email sender_password not configured — skipping.")
        return

    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"[Job Agent] {len(jobs)} New Job(s) — {datetime.now().strftime('%d %b %Y')}"
    msg["From"] = sender
    msg["To"] = recipient

    msg.attach(MIMEText(_build_html(jobs), "html", "utf-8"))

    try:
        with smtplib.SMTP(config.get("smtp_server", "smtp.gmail.com"), config.get("smtp_port", 587)) as server:
            server.starttls()
            server.login(sender, password)
            server.sendmail(sender, recipient, msg.as_string())
        logger.info(f"Email sent to {recipient} with {len(jobs)} jobs")
    except Exception as e:
        logger.error(f"Email send failed: {e}")


def _build_html(jobs: List[Dict]) -> str:
    rows = ""
    for job in jobs:
        color = PLATFORM_COLOR.get(job["platform"].lower(), "#64748b")
        badge = f'<span style="background:{color};color:#fff;padding:2px 8px;border-radius:12px;font-size:11px;">{job["platform"]}</span>'
        rows += f"""
        <tr>
          <td style="padding:12px 10px;border-bottom:1px solid #f1f5f9;">
            <a href="{job['url']}" style="color:#2563eb;font-weight:600;text-decoration:none;">{job['title']}</a>
          </td>
          <td style="padding:12px 10px;border-bottom:1px solid #f1f5f9;color:#374151;">{job['company']}</td>
          <td style="padding:12px 10px;border-bottom:1px solid #f1f5f9;color:#6b7280;">{job['location']}</td>
          <td style="padding:12px 10px;border-bottom:1px solid #f1f5f9;">{badge}</td>
          <td style="padding:12px 10px;border-bottom:1px solid #f1f5f9;color:#9ca3af;font-size:12px;">{job.get('date_posted','') or ''}</td>
        </tr>"""

    return f"""<!DOCTYPE html>
<html>
<head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head>
<body style="font-family:Inter,Arial,sans-serif;background:#f8fafc;margin:0;padding:20px;">
  <div style="max-width:860px;margin:0 auto;background:#fff;border-radius:12px;overflow:hidden;box-shadow:0 1px 3px rgba(0,0,0,.1);">
    <div style="background:linear-gradient(135deg,#1e293b,#334155);padding:28px 32px;">
      <h1 style="margin:0;color:#fff;font-size:22px;">🎨 3D Visualizer Jobs</h1>
      <p style="margin:6px 0 0;color:#94a3b8;font-size:14px;">{len(jobs)} new listing(s) · {datetime.now().strftime('%d %B %Y')}</p>
    </div>
    <div style="padding:24px 32px;">
      <table style="width:100%;border-collapse:collapse;">
        <thead>
          <tr style="background:#f8fafc;">
            <th style="padding:10px;text-align:left;color:#64748b;font-size:12px;text-transform:uppercase;border-bottom:2px solid #e2e8f0;">Title</th>
            <th style="padding:10px;text-align:left;color:#64748b;font-size:12px;text-transform:uppercase;border-bottom:2px solid #e2e8f0;">Company</th>
            <th style="padding:10px;text-align:left;color:#64748b;font-size:12px;text-transform:uppercase;border-bottom:2px solid #e2e8f0;">Location</th>
            <th style="padding:10px;text-align:left;color:#64748b;font-size:12px;text-transform:uppercase;border-bottom:2px solid #e2e8f0;">Platform</th>
            <th style="padding:10px;text-align:left;color:#64748b;font-size:12px;text-transform:uppercase;border-bottom:2px solid #e2e8f0;">Posted</th>
          </tr>
        </thead>
        <tbody>{rows}</tbody>
      </table>
    </div>
    <div style="padding:16px 32px;background:#f8fafc;border-top:1px solid #e2e8f0;">
      <p style="margin:0;color:#9ca3af;font-size:12px;">Sent by Job Agent · lachinquluyev@gmail.com</p>
    </div>
  </div>
</body>
</html>"""
