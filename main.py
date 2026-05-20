import json
import logging
import sys
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("job_agent.log", encoding="utf-8"),
    ],
)
logger = logging.getLogger(__name__)

CONFIG_PATH = Path(__file__).parent / "config.json"


def load_config() -> dict:
    if not CONFIG_PATH.exists():
        logger.error("config.json not found.")
        sys.exit(1)
    with open(CONFIG_PATH, encoding="utf-8") as f:
        config = json.load(f)

    # GitHub Actions / CI: override sensitive values from environment variables
    import os
    if os.getenv("TELEGRAM_BOT_TOKEN"):
        config.setdefault("telegram", {})["bot_token"] = os.environ["TELEGRAM_BOT_TOKEN"]
        config["telegram"]["enabled"] = True
    if os.getenv("TELEGRAM_CHAT_ID"):
        config.setdefault("telegram", {})["chat_id"] = os.environ["TELEGRAM_CHAT_ID"]
    if os.getenv("GMAIL_APP_PASSWORD"):
        config.setdefault("email", {})["sender_password"] = os.environ["GMAIL_APP_PASSWORD"]

    return config


def main():
    logger.info("=" * 55)
    logger.info("  Job Agent — 3D Visualizer / CGI Artist")
    logger.info("=" * 55)

    config = load_config()

    from database import Database
    from filter import filter_jobs
    from notifiers.email_notifier import send_email
    from notifiers.telegram_notifier import send_telegram, send_heartbeat
    from scrapers.artstation_scraper import scrape_artstation
    from scrapers.behance_scraper import scrape_behance
    from scrapers.boss_az import scrape_boss_az
    from scrapers.ish_az import scrape_ish_az
    from scrapers.jobspy_scraper import search_jobs
    from scrapers.linkedin_ddg_scraper import scrape_linkedin_ddg
    from scrapers.local_sites import scrape_local_sites
    from scrapers.seek_scraper import scrape_seek
    from scrapers.social_posts_scraper import scrape_social_posts
    from scrapers.xing_scraper import scrape_xing

    db = Database("jobs.db")
    all_jobs: list = []

    steps = [
        ("[ 1/10] LinkedIn · Indeed · Glassdoor · Bayt",  search_jobs),
        ("[ 2/10] LinkedIn via DDG (IP-block bypass)",     scrape_linkedin_ddg),
        ("[ 3/10] boss.az",                                scrape_boss_az),
        ("[ 4/10] ish.az",                                 scrape_ish_az),
        ("[ 5/10] xing.com",                               scrape_xing),
        ("[ 6/10] seek.com.au · seek.co.nz",               scrape_seek),
        ("[ 7/10] Europe & Canada local sites",            scrape_local_sites),
        ("[ 8/10] artstation.com",                         scrape_artstation),
        ("[ 9/10] behance.net",                            scrape_behance),
        ("[10/10] LinkedIn posts · Community (DDG)",       scrape_social_posts),
    ]

    for label, fn in steps:
        logger.info(label)
        try:
            jobs = fn(config)
            logger.info(f"        → {len(jobs)} jobs found")
            all_jobs.extend(jobs)
        except Exception as e:
            logger.error(f"        ! Error: {e}")

    relevant_jobs = filter_jobs(all_jobs)
    new_jobs = db.filter_new_jobs(relevant_jobs)
    logger.info(f"\nScraped: {len(all_jobs)}  |  Relevant: {len(relevant_jobs)}  |  New: {len(new_jobs)}")

    tg_config = config.get("telegram", {})

    if not new_jobs:
        logger.info("No new jobs this run.")
        # Send one daily heartbeat so the user knows the bot is alive
        if tg_config.get("enabled") and db.should_send_heartbeat():
            send_heartbeat(len(all_jobs), len(relevant_jobs), tg_config)
            db.mark_heartbeat_sent()
        return

    db.save_jobs(new_jobs)
    db.mark_heartbeat_sent()  # Job notification counts as today's heartbeat

    if tg_config.get("enabled"):
        logger.info("Sending Telegram notification...")
        send_telegram(new_jobs, tg_config)

    if config.get("email", {}).get("enabled"):
        logger.info("Sending email notification...")
        send_email(new_jobs, config["email"])

    logger.info(f"\nDone! Notified about {len(new_jobs)} new jobs.")


if __name__ == "__main__":
    main()
