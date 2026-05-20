import logging
from typing import Dict, List

import requests

logger = logging.getLogger(__name__)

TELEGRAM_API = "https://api.telegram.org/bot{token}/sendMessage"

PLATFORM_EMOJI = {
    "linkedin": "💼",
    "indeed": "🔍",
    "glassdoor": "🚪",
    "boss.az": "🇦🇿",
    "ish.az": "🇦🇿",
    "xing.com": "🔷",
    "artstation.com": "🎨",
    "behance.net": "🖼",
    "linkedin_post": "📢",
    "artstation_post": "📢",
    "instagram_post": "📢",
    "web_post": "📢",
    "seek.com.au": "🇦🇺",
    "seek.co.nz": "🇳🇿",
}


def send_telegram(jobs: List[Dict], config: dict):
    token = config.get("bot_token", "").strip()
    chat_id = config.get("chat_id", "").strip()

    if not token or token == "YOUR_BOT_TOKEN_HERE":
        logger.warning("Telegram bot_token not configured — skipping.")
        return
    if not chat_id or chat_id == "YOUR_CHAT_ID_HERE":
        logger.warning("Telegram chat_id not configured — skipping.")
        return

    api_url = TELEGRAM_API.format(token=token)

    # Send in chunks of 10 so messages don't hit Telegram's 4096-char limit
    chunks = [jobs[i : i + 10] for i in range(0, len(jobs), 10)]

    for idx, chunk in enumerate(chunks):
        lines = []
        if idx == 0:
            lines.append(f"🎨 *{len(jobs)} New 3D Visualizer Jobs!*\n")

        for job in chunk:
            emoji = PLATFORM_EMOJI.get(job["platform"].lower(), "📌")
            lines.append(f"{emoji} *{_escape(job['title'])}*")
            lines.append(f"🏢 {_escape(job['company'])}")
            lines.append(f"📍 {_escape(job['location'])}")
            if job.get("date_posted") and job["date_posted"] not in ("nan", "None", ""):
                lines.append(f"📅 {_escape(job['date_posted'])}")
            is_post = "_post" in job.get("platform", "")
            link_label = "View Post" if is_post else "View Job"
            lines.append(f"🔗 [{link_label}]({job['url']})\n")

        message = "\n".join(lines)

        try:
            resp = requests.post(
                api_url,
                json={
                    "chat_id": chat_id,
                    "text": message,
                    "parse_mode": "Markdown",
                    "disable_web_page_preview": True,
                },
                timeout=15,
            )
            resp.raise_for_status()
            logger.info(f"Telegram: sent chunk {idx + 1}/{len(chunks)}")
        except Exception as e:
            logger.error(f"Telegram send failed (chunk {idx + 1}): {e}")


def send_heartbeat(scraped: int, relevant: int, config: dict):
    """Send a daily 'bot is alive' message when no new jobs were found."""
    token = config.get("bot_token", "").strip()
    chat_id = config.get("chat_id", "").strip()
    if not token or not chat_id:
        return

    from datetime import datetime
    now = datetime.now()
    time_str = now.strftime("%H:%M")
    today = now.strftime("%d %B %Y")
    msg = (
        f"🔍 *Yeni elan yoxdur* | {time_str}\n"
        f"─────────────────\n"
        f"📅 {today}\n"
        f"Tapılan: {scraped} elan\n"
        f"Filterdən keçdi: {relevant}\n"
        f"Yeni: 0 ─ hamısı artıq göndərilib"
    )

    api_url = TELEGRAM_API.format(token=token)
    try:
        requests.post(
            api_url,
            json={
                "chat_id": chat_id,
                "text": msg,
                "parse_mode": "Markdown",
                "disable_web_page_preview": True,
            },
            timeout=15,
        )
        logger.info("Telegram: heartbeat sent")
    except Exception as e:
        logger.error(f"Telegram heartbeat failed: {e}")


def _escape(text: str) -> str:
    return str(text).replace("*", "").replace("[", "").replace("]", "").replace("_", " ")
