"""
Social posts scraper — finds LinkedIn posts and community boards where studios
mention needing CGI / Visualization artists (not formal job listings).

Uses site: queries so DDG only returns pages from the target platform,
not aggregator sites or course pages.
"""
import hashlib
import logging
import time
from typing import Dict, List

logger = logging.getLogger(__name__)

# site: queries — DDG only returns pages FROM these domains
_QUERIES = [
    'site:linkedin.com/posts "3D visualiz" OR "CGI artist" OR "ArchViz" hiring OR "looking for"',
    'site:linkedin.com/posts "architectural visualization" OR "architectural visualisation" hiring OR "we need" OR "join"',
    'site:linkedin.com/posts "rendering artist" OR "visualization artist" OR "3D artist" hiring OR "open position"',
    'site:linkedin.com/posts "3D Visualisierung" OR "Architekturvisualisierung" suchen OR stellen OR hiring',
    'site:cgarchitect.com "3D Visualiz" OR "CGI" OR "ArchViz" job OR position OR hiring',
    'site:cgsociety.org "3D Visualiz" OR "CGI artist" OR "rendering artist" job OR hiring',
]

# Only keep URLs that are actual posts/threads, not search/profile pages
_ALLOWED_URL_PATTERNS = [
    "linkedin.com/posts/",
    "linkedin.com/feed/update/",
    "linkedin.com/pulse/",
    "cgarchitect.com",
    "cgsociety.org",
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
        logger.error("ddgs not installed")
        return []

    all_jobs: List[Dict] = []
    seen_ids: set = set()

    with DDGS() as ddgs:
        for query in _QUERIES:
            try:
                results = list(ddgs.text(query, max_results=8, timelimit="m"))
            except Exception as e:
                logger.error(f"Social DDG query error: {e}")
                results = []

            for r in results:
                url = r.get("href", "")
                if not url:
                    continue

                # Only keep URLs from allowed platforms (actual posts, not aggregators)
                if not any(pat in url for pat in _ALLOWED_URL_PATTERNS):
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
