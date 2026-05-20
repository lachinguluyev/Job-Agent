"""
XING scraper — uses DuckDuckGo site:xing.com search instead of HTML scraping,
because XING is a JavaScript SPA that BeautifulSoup cannot parse.
"""
import hashlib
import logging
import time
from typing import Dict, List

logger = logging.getLogger(__name__)

# German-focused queries for xing.com (Germany's dominant professional network)
_XING_QUERIES = [
    'site:xing.com/jobs "3D Visualisierung" OR "Architekturvisualisierung" OR "3D Visualizer"',
    'site:xing.com/jobs "CGI Artist" OR "Visualization Artist" OR "3D Artist"',
    'site:xing.com/jobs "Visualisierungskünstler" OR "3D Visualiser" OR "ArchViz"',
    'site:xing.com/jobs "Rendering Artist" OR "Lighting Artist" OR "Corona" OR "VRay"',
    'site:xing.com/jobs "Interieur Visualisierung" OR "Architectural Render" OR "Unreal Engine" visualization',
]

_LOCATION_HINTS = [
    "Berlin", "Munich", "München", "Hamburg", "Frankfurt", "Cologne", "Köln",
    "Düsseldorf", "Stuttgart", "Dresden", "Leipzig", "Nuremberg", "Nürnberg",
    "Dortmund", "Germany", "Deutschland",
    "Vienna", "Wien", "Austria", "Österreich",
    "Zurich", "Zürich", "Basel", "Switzerland",
    "London", "United Kingdom", "UK",
    "Amsterdam", "Netherlands",
    "Brussels", "Belgium",
    "Stockholm", "Sweden",
    "Oslo", "Norway",
    "Remote", "Homeoffice", "remote",
]


def _extract_location(text: str) -> str:
    for hint in _LOCATION_HINTS:
        if hint.lower() in text.lower():
            return hint
    return "Germany"  # XING is Germany-focused; default to Germany


def scrape_xing(config: dict) -> List[Dict]:
    if not config.get("platforms", {}).get("xing", True):
        return []

    try:
        from ddgs import DDGS
    except ImportError:
        logger.error("ddgs not installed. Run: pip install ddgs")
        return []

    all_jobs: List[Dict] = []
    seen_ids: set = set()

    with DDGS() as ddgs:
        for query in _XING_QUERIES:
            try:
                results = list(ddgs.text(query, max_results=10, timelimit="m"))
            except Exception as e:
                logger.error(f"XING DDG query error: {e}")
                results = []

            for r in results:
                url = r.get("href", "")
                if not url or "xing.com" not in url:
                    continue
                # Only keep job listing URLs (not profile pages, articles, etc.)
                if "/jobs/" not in url and "/stellenangebote/" not in url:
                    continue

                uid = hashlib.md5(url.encode()).hexdigest()
                if uid in seen_ids:
                    continue
                seen_ids.add(uid)

                title = r.get("title", "")
                snippet = r.get("body", "")

                # Split "Job Title | Company Name | XING" style titles
                company = "N/A"
                for sep in [" | ", " - ", " – "]:
                    if sep in title:
                        parts = title.split(sep)
                        title = parts[0].strip()
                        if len(parts) > 1:
                            company = parts[1].strip()
                        break

                all_jobs.append({
                    "id":          uid,
                    "title":       title,
                    "company":     company,
                    "location":    _extract_location(f"{snippet} {title}"),
                    "url":         url,
                    "platform":    "xing.com",
                    "date_posted": "",
                    "description": snippet[:300],
                })

            time.sleep(1)

    logger.info(f"XING: {len(all_jobs)} results found")
    return all_jobs
