"""
Social posts scraper — finds LinkedIn posts and community boards where studios
mention needing CGI / Visualization artists (not formal job listings).

Uses duckduckgo-search library (no API key, no CAPTCHA).
"""
import hashlib
import logging
import time
from typing import Dict, List

logger = logging.getLogger(__name__)

SEARCH_QUERIES = [
    '"cgi artist" "looking for" OR "we need" OR "hiring" linkedin.com/posts',
    '"3d visualizer" OR "3d visualiser" "looking for" OR "hiring" linkedin.com/posts',
    '"architectural visualization" "looking for" OR "need" OR "hiring" linkedin.com',
    '"visualization artist" "join our team" OR "we are looking" linkedin.com',
    '"corona renderer" OR "vray" "3d artist" "hiring" OR "looking" linkedin.com',
    '"looking for" "3d visualization artist" OR "architectural visualizer" studio OR agency',
    '"cgi artist" OR "3d visualizer" "we are hiring" cgarchitect.com OR cgsociety.org',
]

_LOCATION_HINTS = [
    "London", "Manchester", "United Kingdom", "UK",
    "Dublin", "Ireland",
    "Amsterdam", "Netherlands",
    "Berlin", "Munich", "Hamburg", "Germany",
    "Brussels", "Belgium",
    "Zurich", "Geneva", "Switzerland",
    "Stockholm", "Sweden",
    "Oslo", "Norway",
    "Helsinki", "Finland",
    "Tallinn", "Estonia",
    "Madrid", "Barcelona", "Spain",
    "Luxembourg",
    "Copenhagen", "Denmark",
    "Toronto", "Vancouver", "Canada",
    "New York", "Los Angeles", "San Francisco", "United States", "USA",
    "Sydney", "Melbourne", "Australia",
    "Auckland", "New Zealand",
    "Dubai", "UAE",
    "Doha", "Qatar",
    "Kuwait",
    "Remote", "Worldwide", "Global",
]


def _extract_location(text: str) -> str:
    for hint in _LOCATION_HINTS:
        if hint.lower() in text.lower():
            return hint
    return "Online Post"


def scrape_social_posts(config: dict) -> List[Dict]:
    if not config.get("platforms", {}).get("social_posts", True):
        return []

    try:
        from ddgs import DDGS
    except ImportError:
        logger.error("duckduckgo-search not installed. Run: pip install duckduckgo-search")
        return []

    all_jobs: List[Dict] = []
    seen_ids: set = set()

    with DDGS() as ddgs:
        for query in SEARCH_QUERIES:
            try:
                results = list(ddgs.text(query, max_results=8, timelimit="m"))
            except Exception as e:
                logger.error(f"Social DDG query error: {e}")
                results = []

            for r in results:
                url = r.get("href", "")
                if not url:
                    continue
                uid = hashlib.md5(url.encode()).hexdigest()
                if uid in seen_ids:
                    continue
                seen_ids.add(uid)

                title = r.get("title", "")
                snippet = r.get("body", "")

                company = "N/A"
                for sep in [" | ", " - ", " – "]:
                    if sep in title:
                        parts = title.split(sep)
                        title = parts[0].strip()
                        if len(parts) > 1:
                            company = parts[-1].strip()
                        break

                if "linkedin.com" in url:
                    platform = "linkedin_post"
                elif "artstation.com" in url:
                    platform = "artstation_post"
                elif "instagram.com" in url:
                    platform = "instagram_post"
                else:
                    platform = "web_post"

                all_jobs.append({
                    "id":          uid,
                    "title":       title,
                    "company":     company,
                    "location":    _extract_location(snippet),
                    "url":         url,
                    "platform":    platform,
                    "date_posted": "",
                    "description": snippet[:300],
                })

            time.sleep(1)

    logger.info(f"Social posts: {len(all_jobs)} results found")
    return all_jobs
