"""
Scraper for seek.com.au (Australia) and seek.co.nz (New Zealand).
SEEK is the dominant job platform in both countries.
"""

import hashlib
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, List
from urllib.parse import quote_plus

import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0 Safari/537.36"
    ),
    "Accept-Language": "en-AU,en;q=0.9",
}

SEEK_SITES = [
    {
        "name": "seek.com.au",
        "country": "Australia",
        "url": "https://www.seek.com.au/jobs?keywords={kw}&where=All+Australia&sortmode=ListedDate",
    },
    {
        "name": "seek.co.nz",
        "country": "New Zealand",
        "url": "https://www.seek.co.nz/jobs?keywords={kw}&where=All+New+Zealand&sortmode=ListedDate",
    },
]


def _scrape_seek(site: dict, keyword: str) -> List[Dict]:
    url = site["url"].replace("{kw}", quote_plus(keyword))
    jobs = []

    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "lxml")

        # SEEK renders job cards as <article> with data-automation="normalJob"
        cards = (
            soup.find_all("article", attrs={"data-automation": "normalJob"})
            or soup.find_all("article", attrs={"data-card-type": "JobCard"})
            or soup.find_all("article")
        )

        for card in cards[:15]:
            link_el = card.find("a", href=True)
            title_el = (
                card.find(attrs={"data-automation": "jobTitle"})
                or card.find("h3")
                or card.find("h2")
            )
            company_el = (
                card.find(attrs={"data-automation": "jobCompany"})
                or card.find("[class*='company']")
            )
            location_el = card.find(attrs={"data-automation": "jobLocation"})

            if not link_el:
                continue

            href = link_el["href"]
            if not href.startswith("http"):
                base = "https://www." + site["name"]
                href = base + href

            jobs.append({
                "id":          hashlib.md5(href.encode()).hexdigest(),
                "title":       title_el.get_text(strip=True) if title_el else "N/A",
                "company":     company_el.get_text(strip=True) if company_el else "N/A",
                "location":    location_el.get_text(strip=True) if location_el else site["country"],
                "url":         href,
                "platform":    site["name"],
                "date_posted": "",
                "description": "",
            })

    except Exception as e:
        logger.error(f"  {site['name']} error '{keyword}': {e}")

    return jobs


def scrape_seek(config: dict) -> List[Dict]:
    if not config.get("platforms", {}).get("seek", True):
        return []

    keywords = config.get("keywords", ["3D Visualizer"])
    role_kw = [k for k in keywords if any(w in k.lower() for w in
               ["visualizer", "cgi", "architectural", "rendering", "renderer"])]
    if not role_kw:
        role_kw = keywords[:2]

    all_jobs: List[Dict] = []

    for site in SEEK_SITES:
        for keyword in role_kw[:2]:
            logger.info(f"  {site['name']}: '{keyword}'")
            jobs = _scrape_seek(site, keyword)
            logger.info(f"    → {len(jobs)} results")
            all_jobs.extend(jobs)
            time.sleep(0.5)

    return all_jobs
