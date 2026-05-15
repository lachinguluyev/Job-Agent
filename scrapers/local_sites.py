"""
Generic scraper for country-specific job boards across Europe and North America.
Each entry in SITE_CONFIGS describes one site with its search URL template
and CSS selectors for job cards, titles, companies, and links.
"""

import hashlib
import logging
import time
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
    "Accept-Language": "en-US,en;q=0.9",
}

# fmt: off
SITE_CONFIGS = [
    # ── United Kingdom ──────────────────────────────────────────────────
    {
        "name": "reed.co.uk",
        "country": "United Kingdom",
        "url": "https://www.reed.co.uk/jobs/{kw}-jobs?keywords={kw}&locationName=United+Kingdom",
        "card": ["article.job-result", "div.job-result", "article"],
        "title": ["h2", "h3", ".job-result-heading__title"],
        "company": [".job-result-heading__employer", ".employer", ".company"],
        "base_url": "https://www.reed.co.uk",
    },
    {
        "name": "totaljobs.com",
        "country": "United Kingdom",
        "url": "https://www.totaljobs.com/jobs/{kw}/in-united-kingdom",
        "card": ["div.job-title", "article.job", "div[class*='job']"],
        "title": ["h2", "h3", "a[data-at='job-item-title']"],
        "company": [".company-name", ".employer", "[data-at='job-item-company-name']"],
        "base_url": "https://www.totaljobs.com",
    },
    # ── Ireland ──────────────────────────────────────────────────────────
    {
        "name": "irishjobs.ie",
        "country": "Ireland",
        "url": "https://www.irishjobs.ie/ShowResults.aspx?Keywords={kw}&Location=0&Recruiter=Company",
        "card": ["div.jobsearch-result", "li.job", "div[class*='vacancy']"],
        "title": ["h2", "h3", ".jobTitle"],
        "company": [".company", ".employer", ".companyName"],
        "base_url": "https://www.irishjobs.ie",
    },
    # ── Netherlands ──────────────────────────────────────────────────────
    {
        "name": "indeed.nl",
        "country": "Netherlands",
        "url": "https://nl.indeed.com/jobs?q={kw}&l=Nederland",
        "card": ["div.job_seen_beacon", "div.tapItem", "li[class*='job']"],
        "title": ["h2", "span[title]", ".jobTitle"],
        "company": [".companyName", ".company", "[data-testid='company-name']"],
        "base_url": "https://nl.indeed.com",
    },
    # ── Germany ──────────────────────────────────────────────────────────
    {
        "name": "stepstone.de",
        "country": "Germany",
        "url": "https://www.stepstone.de/jobs/{kw}",
        "card": ["article[data-at='job-item']", "div[class*='ResultItem']", "article"],
        "title": ["h2", "[data-at='job-item-title']", ".listing-title"],
        "company": ["[data-at='job-item-company-name']", ".company-name", ".employer"],
        "base_url": "https://www.stepstone.de",
    },
    # ── Belgium ──────────────────────────────────────────────────────────
    {
        "name": "stepstone.be",
        "country": "Belgium",
        "url": "https://www.stepstone.be/en/jobs/{kw}",
        "card": ["article[data-at='job-item']", "article", "div[class*='ResultItem']"],
        "title": ["h2", "[data-at='job-item-title']"],
        "company": ["[data-at='job-item-company-name']", ".company-name"],
        "base_url": "https://www.stepstone.be",
    },
    # ── Switzerland ──────────────────────────────────────────────────────
    {
        "name": "jobs.ch",
        "country": "Switzerland",
        "url": "https://www.jobs.ch/en/vacancies/?term={kw}",
        "card": ["div[class*='JobOffer']", "article", "li[class*='job']"],
        "title": ["h2", "h3", "[class*='title']"],
        "company": ["[class*='company']", "[class*='employer']"],
        "base_url": "https://www.jobs.ch",
    },
    # ── Sweden ───────────────────────────────────────────────────────────
    {
        "name": "arbetsformedlingen.se",
        "country": "Sweden",
        "url": "https://arbetsformedlingen.se/platsbanken/annonser?q={kw}",
        "card": ["pb-card", "div[class*='job']", "article"],
        "title": ["h2", "h3", "[class*='heading']"],
        "company": ["[class*='employer']", "[class*='company']"],
        "base_url": "https://arbetsformedlingen.se",
    },
    # ── Norway ───────────────────────────────────────────────────────────
    {
        "name": "finn.no",
        "country": "Norway",
        "url": "https://www.finn.no/job/fulltime/search.html?q={kw}",
        "card": ["article[class*='sf-search-ad']", "article", "div[class*='ad-link']"],
        "title": ["h2", "h3", "[class*='heading']", "[data-testid='ad-title']"],
        "company": ["[class*='employer']", "[class*='company']", "span[class*='caption']"],
        "base_url": "https://www.finn.no",
    },
    # ── Finland ──────────────────────────────────────────────────────────
    {
        "name": "duunitori.fi",
        "country": "Finland",
        "url": "https://duunitori.fi/tyopaikat?haku={kw}",
        "card": ["div[class*='job-box']", "article", "li[class*='job']"],
        "title": ["h2", "h3", "[class*='title']"],
        "company": ["[class*='employer']", "[class*='company']"],
        "base_url": "https://duunitori.fi",
    },
    # ── Estonia ──────────────────────────────────────────────────────────
    {
        "name": "cv.ee",
        "country": "Estonia",
        "url": "https://www.cv.ee/en/search?q={kw}",
        "card": ["article[class*='vacancy']", "div[class*='vacancy']", "article"],
        "title": ["h2", "h3", "[class*='vacancy__title']"],
        "company": ["[class*='employer']", "[class*='company']"],
        "base_url": "https://www.cv.ee",
    },
    # ── Spain ────────────────────────────────────────────────────────────
    {
        "name": "infojobs.net",
        "country": "Spain",
        "url": "https://www.infojobs.net/jobsearch/search-results/list.xhtml?keyword={kw}",
        "card": ["li[class*='ij-OfferCard']", "div[class*='offerItem']", "li"],
        "title": ["h2", "h3", "[class*='offer-title']"],
        "company": ["[class*='company']", "[class*='employer']"],
        "base_url": "https://www.infojobs.net",
    },
    # ── Luxembourg ───────────────────────────────────────────────────────
    {
        "name": "jobs.lu",
        "country": "Luxembourg",
        "url": "https://www.jobs.lu/en/job-offers/?keywords={kw}",
        "card": ["div[class*='job-list-item']", "article", "li[class*='job']"],
        "title": ["h2", "h3", "[class*='title']"],
        "company": ["[class*='company']", "[class*='employer']"],
        "base_url": "https://www.jobs.lu",
    },
    # ── Denmark ──────────────────────────────────────────────────────────
    {
        "name": "jobindex.dk",
        "country": "Denmark",
        "url": "https://www.jobindex.dk/jobsoegning?q={kw}&lang=en",
        "card": ["div[class*='PaidJob']", "div[class*='jix_robotjob']", "div.jix-toolbar-top", "li[class*='job']", "article"],
        "title": ["h2", "h3", "b", "[class*='title']"],
        "company": ["[class*='company']", "[class*='employer']", "span.jix-toolbar-top__company"],
        "base_url": "https://www.jobindex.dk",
    },
    # ── Canada ───────────────────────────────────────────────────────────
    {
        "name": "workopolis.com",
        "country": "Canada",
        "url": "https://www.workopolis.com/jobsearch/find-jobs?ak={kw}&l=Canada",
        "card": ["div[class*='JobCard']", "article", "li[class*='result']"],
        "title": ["h2", "h3", "[class*='title']"],
        "company": ["[class*='company']", "[class*='employer']"],
        "base_url": "https://www.workopolis.com",
    },
]
# fmt: on


def _try_selectors(tag, selectors: List[str]) -> str:
    for sel in selectors:
        el = tag.select_one(sel)
        if el:
            return el.get_text(strip=True)
    return "N/A"


def _scrape_site(site: dict, keyword: str) -> List[Dict]:
    kw_enc = quote_plus(keyword)
    url = site["url"].replace("{kw}", kw_enc)
    jobs = []

    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "lxml")

        cards = []
        for sel in site["card"]:
            cards = soup.select(sel)
            if cards:
                break

        for card in cards[:15]:
            link_el = card.find("a", href=True)
            if not link_el:
                continue

            href = link_el["href"]
            if not href.startswith("http"):
                href = site["base_url"].rstrip("/") + "/" + href.lstrip("/")

            jobs.append({
                "id":          hashlib.md5(href.encode()).hexdigest(),
                "title":       _try_selectors(card, site["title"]),
                "company":     _try_selectors(card, site["company"]),
                "location":    site["country"],
                "url":         href,
                "platform":    site["name"],
                "date_posted": "",
                "description": "",
            })

    except Exception as e:
        logger.error(f"  {site['name']} error '{keyword}': {e}")

    return jobs


def scrape_local_sites(config: dict) -> List[Dict]:
    if not config.get("platforms", {}).get("local_sites", True):
        return []

    # Use only role-title keywords for local sites to avoid noise
    keywords = config.get("keywords", ["3D Visualizer"])
    role_kw = [k for k in keywords if any(w in k.lower() for w in
               ["visualizer", "cgi", "architectural", "rendering", "renderer"])]
    if not role_kw:
        role_kw = keywords[:3]

    all_jobs: List[Dict] = []

    tasks = [(site, kw) for site in SITE_CONFIGS for kw in role_kw[:2]]

    with ThreadPoolExecutor(max_workers=6) as pool:
        futures = {pool.submit(_scrape_site, site, kw): (site["name"], kw) for site, kw in tasks}
        for future in as_completed(futures):
            name, kw = futures[future]
            try:
                jobs = future.result()
                logger.info(f"  {name} '{kw}' → {len(jobs)} results")
                all_jobs.extend(jobs)
            except Exception as e:
                logger.error(f"  {name} '{kw}' error: {e}")

    return all_jobs
