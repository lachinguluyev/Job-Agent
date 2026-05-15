import hashlib
import logging
from typing import Dict, List

import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

BASE_URL = "https://www.xing.com"


def scrape_xing(config: dict) -> List[Dict]:
    if not config.get("platforms", {}).get("xing", True):
        return []

    keywords = config.get("keywords", ["3D Visualizer"])
    jobs = []
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.9,de;q=0.8",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    }

    for keyword in keywords[:2]:
        try:
            url = f"{BASE_URL}/jobs/search?keywords={keyword.replace(' ', '+')}&sort=date"
            logger.info(f"  xing.com: '{keyword}'")
            resp = requests.get(url, headers=headers, timeout=15)
            resp.raise_for_status()

            soup = BeautifulSoup(resp.text, "lxml")

            # xing uses data attributes and various class patterns
            cards = (
                soup.find_all("article", attrs={"data-testid": True})
                or soup.find_all("div", class_="job-teaser")
                or soup.find_all("li", class_="jobs-search-result")
            )

            for card in cards[:15]:
                try:
                    title_el = (
                        card.find("h2")
                        or card.find("h3")
                        or card.find(attrs={"data-testid": "job-title"})
                    )
                    company_el = card.find(
                        attrs={"data-testid": "company-name"}
                    ) or card.find(class_="company")
                    location_el = card.find(
                        attrs={"data-testid": "location"}
                    ) or card.find(class_="location")
                    link_el = card.find("a", href=True)

                    if not link_el:
                        continue

                    job_url = link_el["href"]
                    if not job_url.startswith("http"):
                        job_url = BASE_URL + job_url

                    jobs.append(
                        {
                            "id": hashlib.md5(job_url.encode()).hexdigest(),
                            "title": title_el.get_text(strip=True) if title_el else "N/A",
                            "company": company_el.get_text(strip=True) if company_el else "N/A",
                            "location": location_el.get_text(strip=True) if location_el else "Europe",
                            "url": job_url,
                            "platform": "xing.com",
                            "date_posted": "",
                            "description": "",
                        }
                    )
                except Exception:
                    continue

        except Exception as e:
            logger.error(f"  xing.com error '{keyword}': {e}")

    return jobs
