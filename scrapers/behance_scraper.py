"""
Behance Creative Opportunities scraper — CGI / 3D / Motion roles.
Uses duckduckgo-search to find Behance job/hiring posts indexed by search engines.
"""
import hashlib
import logging
import time
from typing import Dict, List

logger = logging.getLogger(__name__)

QUERIES = [
    '"3d visualizer" OR "cgi artist" OR "architectural visualization" behance.net hiring OR job',
    '"3d artist" OR "rendering artist" OR "visualization artist" behance.net job OR hire',
    '"cgi" OR "3d visualization" behance.net/joblist',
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
    return "Remote"


def scrape_behance(config: dict) -> List[Dict]:
    if not config.get("platforms", {}).get("behance", True):
        return []

    try:
        from ddgs import DDGS
    except ImportError:
        logger.error("duckduckgo-search not installed. Run: pip install duckduckgo-search")
        return []

    all_jobs: List[Dict] = []
    seen_ids: set = set()

    with DDGS() as ddgs:
        for query in QUERIES:
            try:
                results = list(ddgs.text(query, max_results=10, timelimit="m"))
            except Exception as e:
                logger.error(f"Behance DDG query error: {e}")
                results = []

            for r in results:
                url = r.get("href", "")
                if not url or "behance.net" not in url.lower():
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

                all_jobs.append({
                    "id":          uid,
                    "title":       title,
                    "company":     company,
                    "location":    _extract_location(snippet),
                    "url":         url,
                    "platform":    "behance.net",
                    "date_posted": "",
                    "description": snippet[:300],
                })

            time.sleep(1)

    logger.info(f"Behance: {len(all_jobs)} jobs found")
    return all_jobs
