import hashlib
import logging
from typing import Dict, List

logger = logging.getLogger(__name__)


def search_jobs(config: dict) -> List[Dict]:
    try:
        from jobspy import scrape_jobs
    except ImportError:
        logger.error("jobspy not installed. Run: pip install python-jobspy")
        return []

    keywords = config.get("keywords", ["3D Visualizer"])
    locations = config.get("locations", ["Remote"])
    hours_old = config.get("hours_old", 24)
    max_results = config.get("max_results_per_search", 20)

    platforms_cfg = config.get("platforms", {})
    site_names = []
    if platforms_cfg.get("linkedin", True):
        site_names.append("linkedin")
    if platforms_cfg.get("indeed", True):
        site_names.append("indeed")
    if platforms_cfg.get("glassdoor", True):
        site_names.append("glassdoor")

    if not site_names:
        return []

    all_jobs = []

    # Group keywords into two broad OR-queries to minimise request count
    # Query 1: role titles  |  Query 2: software tools
    role_keywords = [k for k in keywords if any(w in k.lower() for w in ["visualizer", "cgi", "architectural", "renderer", "rendering"])]
    tool_keywords = [k for k in keywords if any(w in k.lower() for w in ["3ds max", "corona", "vray", "unreal", "photoshop", "ai "])]

    search_groups = []
    if role_keywords:
        search_groups.append(" OR ".join(f'"{k}"' for k in role_keywords))
    if tool_keywords:
        search_groups.append(" OR ".join(f'"{k}"' for k in tool_keywords))
    if not search_groups:
        search_groups = [keywords[0]]

    for query in search_groups:
        for location in locations:
            try:
                logger.info(f"  jobspy: [{query[:60]}...] @ '{location}'")
                jobs_df = scrape_jobs(
                    site_name=site_names,
                    search_term=query,
                    location=location,
                    results_wanted=max_results,
                    hours_old=hours_old,
                    linkedin_fetch_description=False,
                )

                if jobs_df is None or jobs_df.empty:
                    continue

                for _, row in jobs_df.iterrows():
                    job_url = str(row.get("job_url", "")).strip()
                    if not job_url or job_url == "nan":
                        continue

                    job_id = hashlib.md5(job_url.encode()).hexdigest()
                    desc = row.get("description", "") or ""

                    all_jobs.append(
                        {
                            "id": job_id,
                            "title": str(row.get("title", "N/A")),
                            "company": str(row.get("company", "N/A")),
                            "location": str(row.get("location", location)),
                            "url": job_url,
                            "platform": str(row.get("site", "N/A")),
                            "date_posted": str(row.get("date_posted", "")),
                            "description": str(desc)[:400],
                        }
                    )
            except Exception as e:
                logger.error(f"  jobspy error @ '{location}': {e}")

    return all_jobs
