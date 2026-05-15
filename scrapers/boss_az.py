import hashlib
import logging
from typing import Dict, List

import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

BASE_URL = "https://boss.az"


def scrape_boss_az(config: dict) -> List[Dict]:
    if not config.get("platforms", {}).get("boss_az", True):
        return []

    keywords = config.get("keywords", ["3D Visualizer"])
    jobs = []
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
        "Accept-Language": "az,en;q=0.9",
    }

    for keyword in keywords[:3]:
        try:
            url = f"{BASE_URL}/vacancies?search%5Bkeyword%5D={keyword.replace(' ', '+')}"
            logger.info(f"  boss.az: '{keyword}'")
            resp = requests.get(url, headers=headers, timeout=15)
            resp.raise_for_status()

            soup = BeautifulSoup(resp.text, "lxml")
            cards = (
                soup.find_all("div", class_="results-i")
                or soup.find_all("article", class_="vacancy")
                or soup.find_all("div", class_="vacancy-item")
            )

            for card in cards[:15]:
                try:
                    title_el = (
                        card.find("h3")
                        or card.find("h2")
                        or card.find(class_="results-i-title")
                    )
                    company_el = card.find(class_="results-i-company") or card.find(
                        class_="company-name"
                    )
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
                            "location": "Baku, Azerbaijan",
                            "url": job_url,
                            "platform": "boss.az",
                            "date_posted": "",
                            "description": "",
                        }
                    )
                except Exception:
                    continue

        except Exception as e:
            logger.error(f"  boss.az error '{keyword}': {e}")

    return jobs
