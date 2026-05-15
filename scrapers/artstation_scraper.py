"""
ArtStation Jobs scraper — CGI / 3D Visualization roles.
Uses duckduckgo-search to find publicly-indexed ArtStation job pages.
"""
import hashlib
import logging
import time
from typing import Dict, List

logger = logging.getLogger(__name__)

QUERIES = [
    '"3d visualizer" OR "cgi artist" OR "architectural visualization" artstation.com',
    '"rendering artist" OR "3d artist" OR "unreal engine artist" artstation.com jobs',
    'magazine.artstation.com "weekly job roundup" "3d" OR "cgi" OR "visualization"',
    '"3d artist" OR "cgi artist" OR "visualization" "looking for" OR "hiring" artstation',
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


def scrape_artstation(config: dict) -> List[Dict]:
    if not config.get("platforms", {}).get("artstation", True):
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
                logger.error(f"ArtStation DDG query error: {e}")
                results = []

            for r in results:
                url = r.get("href", "")
                if not url:
                    continue
                # Accept artstation.com pages and community CGI job boards
                if not any(d in url for d in [
                    "artstation.com",
                    "animationandvfxjobs.com",
                    "cgarchitect.com",
                    "cgsociety.org",
                ]):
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
                    "platform":    "artstation.com",
                    "date_posted": "",
                    "description": snippet[:300],
                })

            time.sleep(1)

    logger.info(f"ArtStation: {len(all_jobs)} jobs found")
    return all_jobs
