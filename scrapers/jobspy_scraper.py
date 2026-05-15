import hashlib
import logging
from typing import Dict, List

logger = logging.getLogger(__name__)

# jobspy site → which regions it covers well
SITE_REGIONS = {
    "linkedin":  ["europe", "north_america", "oceania", "middle_east"],
    "indeed":    ["europe", "north_america", "oceania"],
    "glassdoor": ["europe", "north_america"],
    "bayt":      ["middle_east"],
}


def _all_locations(config: dict) -> List[str]:
    locs = config.get("locations", {})
    if isinstance(locs, list):
        return locs
    result = []
    for region_locs in locs.values():
        result.extend(region_locs)
    return result


def search_jobs(config: dict) -> List[Dict]:
    try:
        from jobspy import scrape_jobs
    except ImportError:
        logger.error("jobspy not installed.")
        return []

    keywords   = config.get("keywords", ["3D Visualizer"])
    hours_old  = config.get("hours_old", 24)
    max_res    = config.get("max_results_per_search", 20)
    platforms  = config.get("platforms", {})

    site_names = [s for s in ["linkedin", "indeed", "glassdoor", "bayt"] if platforms.get(s, False)]
    if not site_names:
        return []

    all_locations = _all_locations(config)

    # Build two broad OR-queries: one for role titles, one for software tools
    role_kw = [k for k in keywords if any(w in k.lower() for w in
               ["visualizer", "cgi", "architectural", "renderer", "rendering", "3d artist"])]
    tool_kw = [k for k in keywords if any(w in k.lower() for w in
               ["3ds max", "corona", "vray", "unreal", "photoshop", "ai "])]

    queries = []
    if role_kw:
        queries.append(" OR ".join(f'"{k}"' for k in role_kw))
    if tool_kw:
        queries.append(" OR ".join(f'"{k}"' for k in tool_kw))
    if not queries:
        queries = [keywords[0]]

    all_jobs: List[Dict] = []

    for query in queries:
        for location in all_locations:
            try:
                logger.info(f"  jobspy: [{query[:55]}...] @ {location}")
                jobs_df = scrape_jobs(
                    site_name=site_names,
                    search_term=query,
                    location=location,
                    results_wanted=max_res,
                    hours_old=hours_old,
                    linkedin_fetch_description=False,
                )
                if jobs_df is None or jobs_df.empty:
                    continue

                for _, row in jobs_df.iterrows():
                    job_url = str(row.get("job_url", "")).strip()
                    if not job_url or job_url == "nan":
                        continue

                    desc = row.get("description", "") or ""
                    all_jobs.append({
                        "id":          hashlib.md5(job_url.encode()).hexdigest(),
                        "title":       str(row.get("title", "N/A")),
                        "company":     str(row.get("company", "N/A")),
                        "location":    str(row.get("location", location)),
                        "url":         job_url,
                        "platform":    str(row.get("site", "N/A")),
                        "date_posted": str(row.get("date_posted", "")),
                        "description": str(desc)[:400],
                    })
            except Exception as e:
                logger.error(f"  jobspy error @ {location}: {e}")

    return all_jobs
