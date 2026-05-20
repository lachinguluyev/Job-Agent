"""
LinkedIn job scraper via DuckDuckGo — works on GitHub Actions.
jobspy directly scrapes LinkedIn, which blocks cloud provider IPs (Azure/AWS).
This scraper uses DDG site:linkedin.com/jobs queries instead — same results,
no IP blocking, no authentication needed.
"""
import hashlib
import logging
import time
from typing import Dict, List

logger = logging.getLogger(__name__)

_QUERIES = [
    'site:linkedin.com/jobs "3D Visualiz" OR "CGI Artist" OR "ArchViz"',
    'site:linkedin.com/jobs "Architectural Visualiz" OR "3D Render" artist',
    'site:linkedin.com/jobs "3D Visualisierung" OR "Architekturvisualisier"',
    'site:linkedin.com/jobs "Corona" OR "VRay" OR "V-Ray" "3D artist" OR "rendering artist"',
    'site:linkedin.com/jobs "Lighting Artist" OR "Shading Artist" architectural',
    'site:linkedin.com/jobs "Visualization Designer" OR "Visualisation Designer" architecture',
    'site:linkedin.com/jobs "Unreal Engine" architectural OR visualization artist',
]

_LOCATION_HINTS = [
    "London", "Manchester", "Birmingham", "Bristol", "Edinburgh", "Glasgow",
    "United Kingdom", "England", "Scotland", "Wales", "UK",
    "Dublin", "Ireland",
    "Amsterdam", "Rotterdam", "Netherlands",
    "Berlin", "Munich", "Hamburg", "Frankfurt", "Cologne", "Stuttgart",
    "Germany", "Deutschland",
    "Brussels", "Antwerp", "Belgium",
    "Zurich", "Geneva", "Basel", "Switzerland",
    "Stockholm", "Gothenburg", "Sweden",
    "Oslo", "Bergen", "Norway",
    "Helsinki", "Finland",
    "Tallinn", "Estonia",
    "Madrid", "Barcelona", "Spain",
    "Luxembourg",
    "Copenhagen", "Denmark",
    "Toronto", "Vancouver", "Montreal", "Canada",
    "New York", "Los Angeles", "San Francisco", "Chicago", "Seattle",
    "Boston", "Austin", "United States", "USA",
    "Sydney", "Melbourne", "Brisbane", "Australia",
    "Auckland", "Wellington", "New Zealand",
    "Dubai", "UAE", "United Arab Emirates",
    "Doha", "Qatar",
    "Kuwait",
    "Remote", "Worldwide", "Global", "Hybrid",
]


def _extract_location(text: str) -> str:
    for hint in _LOCATION_HINTS:
        if hint.lower() in text.lower():
            return hint
    return ""


def scrape_linkedin_ddg(config: dict) -> List[Dict]:
    if not config.get("platforms", {}).get("linkedin", True):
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
                results = list(ddgs.text(query, max_results=10, timelimit="m"))
            except Exception as e:
                logger.error(f"LinkedIn DDG error: {e}")
                results = []

            for r in results:
                url = r.get("href", "")
                # Only keep actual job listing pages, not search result pages
                if not url or "linkedin.com/jobs/view/" not in url:
                    continue

                uid = hashlib.md5(url.encode()).hexdigest()
                if uid in seen_ids:
                    continue
                seen_ids.add(uid)

                raw_title = r.get("title", "")
                snippet = r.get("body", "")

                # LinkedIn DDG titles: "Job Title - Company | LinkedIn"
                title = raw_title
                company = "N/A"
                for sep in [" - ", " at ", " | "]:
                    if sep in raw_title:
                        parts = raw_title.split(sep)
                        title = parts[0].strip()
                        candidate = parts[1].replace("| LinkedIn", "").replace("LinkedIn", "").strip()
                        if candidate:
                            company = candidate
                        break

                location = _extract_location(f"{snippet} {raw_title}") or "Europe"

                all_jobs.append({
                    "id":          uid,
                    "title":       title,
                    "company":     company,
                    "location":    location,
                    "url":         url,
                    "platform":    "linkedin",
                    "date_posted": "",
                    "description": snippet[:400],
                })

            time.sleep(1)

    logger.info(f"LinkedIn DDG: {len(all_jobs)} results found")
    return all_jobs
