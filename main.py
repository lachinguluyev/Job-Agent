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
        logger.error("config.json not found — copy config.json and fill in your credentials.")
        sys.exit(1)
    with open(CONFIG_PATH, encoding="utf-8") as f:
        return json.load(f)


def main():
    logger.info("=" * 50)
    logger.info("  Job Agent — 3D Visualizer / CGI Artist")
    logger.info("=" * 50)

    config = load_config()

    from database import Database
    from notifiers.email_notifier import send_email
    from notifiers.telegram_notifier import send_telegram
    from scrapers.boss_az import scrape_boss_az
    from scrapers.ish_az import scrape_ish_az
    from scrapers.jobspy_scraper import search_jobs
    from scrapers.xing_scraper import scrape_xing

    db = Database("jobs.db")
    all_jobs: list = []

    logger.info("[ 1/4 ] LinkedIn · Indeed · Glassdoor")
    jobs = search_jobs(config)
    logger.info(f"        → {len(jobs)} jobs")
    all_jobs.extend(jobs)

    logger.info("[ 2/4 ] boss.az")
    jobs = scrape_boss_az(config)
    logger.info(f"        → {len(jobs)} jobs")
    all_jobs.extend(jobs)

    logger.info("[ 3/4 ] ish.az")
    jobs = scrape_ish_az(config)
    logger.info(f"        → {len(jobs)} jobs")
    all_jobs.extend(jobs)

    logger.info("[ 4/4 ] xing.com")
    jobs = scrape_xing(config)
    logger.info(f"        → {len(jobs)} jobs")
    all_jobs.extend(jobs)

    new_jobs = db.filter_new_jobs(all_jobs)
    logger.info(f"\nTotal scraped: {len(all_jobs)}  |  New (unseen): {len(new_jobs)}")

    if not new_jobs:
        logger.info("No new jobs today. Check again tomorrow!")
        return

    db.save_jobs(new_jobs)

    if config.get("telegram", {}).get("enabled"):
        logger.info("Sending Telegram notification...")
        send_telegram(new_jobs, config["telegram"])

    if config.get("email", {}).get("enabled"):
        logger.info("Sending email notification...")
        send_email(new_jobs, config["email"])

    logger.info(f"\nDone! Notified about {len(new_jobs)} new jobs.")


if __name__ == "__main__":
    main()
