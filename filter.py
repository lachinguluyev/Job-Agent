"""
Relevance filter — Lachin Guluyev (CGI Artist / 3D Visualization Artist).
Job title must match at least ONE role keyword and NONE of the blocklist.
Date filter: rolling 30-day window from today.
"""

import re
from datetime import datetime, timedelta
from typing import Dict, List
import logging

logger = logging.getLogger(__name__)

ROLE_KEYWORDS = [
    # Core role titles
    "architectural visualis",   # visualiser / visualizer / visualisation
    "architectural visual",
    "architectural render",
    "architectural cgi",
    "archviz",
    "arch viz",
    "3d visualization artist",
    "3d visualisation artist",
    "3d visualizer",
    "3d visualiser",
    "cgi artist",
    "cgi ",
    "visualization artist",
    "visualisation artist",
    "visualization specialist",
    "visualisation specialist",
    "visualization designer",   # e.g. "Visualization Designer" at ONVO
    "visualisation designer",
    "vis specialist",
    "rendering artist",
    "render artist",
    "rendering specialist",
    "3d render",
    "3d artist",
    "3d anim",
    # Lighting & shading
    "lighting artist",
    "lighting and shading",
    "shading artist",
    "lookdev",
    "look dev",
    # Real-time / Unreal
    "unreal engine artist",
    "unreal artist",
    "real-time artist",
    "realtime artist",
    "real time artist",
    # Software-specific roles
    "corona renderer artist",
    "corona render artist",
    "corona artist",
    "vray artist",
    "v-ray artist",
    "vray render",
    "v-ray render",
    "3ds max corona",
    "3ds max unreal",
    "3ds max vray",
    "3ds max v-ray",
    # German equivalents
    "architekturvisualisier",
    "visualisierungsk",
    "visualisierung",
    "3d-artist",
    "cgi-artist",
    "renderkünstler",
    "rendering-artist",
    "visualisierungsspezialist",
    "archviz artist",
    "architectural visualizer",
    "interieur-visualis",       # Interieur-Visualisierungen
    "produkt-visualis",
]

BLOCKLIST = [
    "software engineer",
    "software developer",
    "web developer",
    "frontend",
    "backend",
    "fullstack",
    "full stack",
    "full-stack",
    "data analyst",
    "data scientist",
    "machine learning",
    "devops",
    "accountant",
    "accounting",
    "marketing",
    "sales ",
    "business develop",
    "project manager",
    "product manager",
    "recruiter",
    "talent acquisition",
    "hr ",
    "human resource",
    "lawyer",
    "legal",
    "nurse",
    "doctor",
    "driver",
    "warehouse",
    "electrician",
    "plumber",
    "cleaner",
    "security guard",
    "customer service",
    "customer support",
    "receptionist",
    "cashier",
    "teacher",
    "finance",
    "auditor",
    "civil engineer",
    "structural engineer",
    "mechanical engineer",
    "electrical engineer",
    "quantity surveyor",
    "cad operator",
    "cad technician",
    "cad designer",
    "bim ",
    "revit",
]

# URL domain fragments that belong to course/training sites, not employers
_COURSE_DOMAINS = [
    "udemy.com", "coursera.org", "skillshare.com", "linkedin.com/learning",
    "pluralsight.com", "domestika.org", "gumroad.com", "teachable.com",
    "thinkific.com", "instituteofanalytics", "analyticsvidhya",
    "instituteofdesign", "designinstitute", "artinstitute",
]

# Signals in combined title+description+company that mean "this is a course, not a job"
_COURSE_SIGNALS = [
    "enroll now", "enrol now", "enroll today", "enrol today",
    "register now", "sign up now", "sign up for",
    "online course", "free course", "paid course",
    "training course", "training program",
    "learn 3d", "learn architectural", "learn visualization",
    "bootcamp", "certification course", "get certified",
    "watch tutorial", "watch the course",
]

# Words in the URL path that strongly indicate course content
_COURSE_URL_PATH_SIGNALS = [
    "/course/", "/courses/", "/tutorial/", "/tutorials/",
    "/learn/", "/training/", "/bootcamp/", "/certification/",
    "/enroll", "/enrol",
]

# If location == "Online Post" the URL must be from one of these trusted platforms
_TRUSTED_ONLINE_PLATFORMS = [
    "linkedin.com",
    "artstation.com",
    "cgarchitect.com",
    "cgsociety.org",
    "animationandvfxjobs.com",
    "behance.net",
    "instagram.com",
    "twitter.com",
    "x.com",
]

# URL domains that are never job listings
_SPAM_URL_DOMAINS = [
    "blogspot.", "wordpress.com", "tumblr.com", "medium.com",
    "wix.com", "weebly.com", "squarespace.com",
    "pinterest.com", "quora.com", "reddit.com",
    "wikipedia.org", "youtube.com", "vimeo.com",
    "slideshare.net", "scribd.com", "issuu.com",
    "academia.edu", "researchgate.net",
    # Job aggregator search pages (not individual listings)
    "careerjet.", "jobstreet.", "jooble.", "simplyhired.",
    "ziprecruiter.", "monster.", "jobrapido.", "adzuna.",
    "totaljobs.", "cv-library.", "cwjobs.", "reed.co.uk",
    "glassdoor.com/Job/", "indeed.com/jobs", "indeed.com/q-",
    "joindoor.", "jobsora.", "neuvoo.", "talent.com",
]

# Old year in URL path (e.g. blogspot.com/2021/11/...)
_URL_OLD_YEAR_RE = re.compile(r'/(201\d|202[0-5])/')

# Target country / city keywords — job location must contain at least one
_TARGET_LOCATION_HINTS = {
    # UK
    "united kingdom", "uk", "england", "scotland", "wales",
    "london", "manchester", "birmingham", "glasgow", "edinburgh",
    "bristol", "leeds", "sheffield", "liverpool", "oxford", "cambridge", "cardiff",
    # Ireland
    "ireland", "dublin", "cork", "galway",
    # Netherlands
    "netherlands", "amsterdam", "rotterdam", "utrecht", "eindhoven", "hague",
    # Germany
    "germany", "berlin", "munich", "münchen", "hamburg", "frankfurt",
    "cologne", "köln", "düsseldorf", "stuttgart", "dresden", "leipzig",
    "dortmund", "mönchengladbach", "monchengladbach", "nuremberg", "nürnberg",
    "norrköping", "norrkoping",
    # Belgium
    "belgium", "brussels", "antwerp", "ghent",
    # Switzerland
    "switzerland", "zurich", "zürich", "geneva", "bern", "basel", "lausanne",
    # Sweden
    "sweden", "stockholm", "gothenburg", "malmö", "malmo", "göteborg",
    # Norway
    "norway", "oslo", "bergen", "trondheim",
    # Finland
    "finland", "helsinki", "tampere",
    # Estonia
    "estonia", "tallinn",
    # Spain
    "spain", "madrid", "barcelona", "valencia", "seville",
    # Luxembourg
    "luxembourg",
    # Denmark
    "denmark", "copenhagen",
    # Canada
    "canada", "toronto", "vancouver", "montreal", "calgary", "ottawa",
    # United States
    "united states", "usa", "u.s.a",
    "new york", "los angeles", "san francisco", "chicago", "seattle",
    "boston", "miami", "austin", "denver", "portland", "atlanta",
    "dallas", "houston", "washington", "brooklyn", "manhattan",
    "san jose", "san diego", "phoenix", "nashville", "minneapolis",
    # Australia
    "australia", "sydney", "melbourne", "brisbane", "perth", "adelaide",
    # New Zealand
    "new zealand", "auckland", "wellington",
    # Middle East
    "dubai", "uae", "united arab emirates",
    "qatar", "doha",
    "kuwait",
    # Remote / worldwide
    "remote", "worldwide", "global", "anywhere", "distributed", "hybrid",
}

# Regex: catches US locations written as "Dallas, TX" or "Park Ridge, NJ, US"
_US_STATE_RE = re.compile(
    r',\s*(AL|AK|AZ|AR|CA|CO|CT|DE|FL|GA|HI|ID|IL|IN|IA|KS|KY|LA|ME|MD|'
    r'MA|MI|MN|MS|MO|MT|NE|NV|NH|NJ|NM|NY|NC|ND|OH|OK|OR|PA|RI|SC|SD|'
    r'TN|TX|UT|VT|VA|WA|WV|WI|WY|DC)(\s*,|\s*$)',
    re.IGNORECASE
)


def _is_target_location(location: str) -> bool:
    if not location or location.strip() in ("", "nan", "none"):
        return True  # Unknown location — allow through
    loc = location.lower()
    if any(hint in loc for hint in _TARGET_LOCATION_HINTS):
        return True
    if _US_STATE_RE.search(location):
        return True
    return False


_CUTOFF_DAYS = 30


def is_recent(job: Dict) -> bool:
    """Return False if date_posted is clearly older than 30 days."""
    date = str(job.get("date_posted", "") or "").strip().lower()
    if not date or date in ("nan", "none", "nat", ""):
        return True  # No date info — allow through

    now = datetime.now()
    cutoff = now - timedelta(days=_CUTOFF_DAYS)

    # ISO date: "2026-05-10"
    try:
        dt = datetime.strptime(date[:10], "%Y-%m-%d")
        return dt >= cutoff
    except ValueError:
        pass

    # "X days ago"
    m = re.search(r'(\d+)\s*day', date, re.IGNORECASE)
    if m:
        return int(m.group(1)) <= _CUTOFF_DAYS

    # "X weeks ago"
    m = re.search(r'(\d+)\s*week', date, re.IGNORECASE)
    if m:
        return int(m.group(1)) <= 4

    # "X months ago"
    m = re.search(r'(\d+)\s*month', date, re.IGNORECASE)
    if m:
        return int(m.group(1)) <= 1  # only "1 month ago" is within ~30 days

    # Contains a year
    m = re.search(r'\b(20\d{2})\b', date)
    if m:
        return int(m.group(1)) >= now.year  # previous year = too old

    return True  # Unknown format — allow through


def is_relevant(job: Dict) -> bool:
    title = job.get("title", "").lower()
    url = job.get("url", "").lower()
    description = job.get("description", "").lower()
    company = job.get("company", "").lower()
    location = job.get("location", "").lower()

    # Pad with spaces so "cgi " matches "Senior Artist - CGI" at end of string
    title_padded = f" {title} "

    # Must match at least one role keyword
    if not any(kw in title_padded for kw in ROLE_KEYWORDS):
        return False

    # Must not match any blocklist term
    if any(kw in title_padded for kw in BLOCKLIST):
        return False

    # Reject spam/blog/non-job URL domains
    if any(dom in url for dom in _SPAM_URL_DOMAINS):
        return False

    # Reject URLs with old years in the path (e.g. /2021/11/)
    if _URL_OLD_YEAR_RE.search(url):
        return False

    # Reject course/training content
    combined = f"{title} {description} {company}"
    if any(sig in combined for sig in _COURSE_SIGNALS):
        return False
    if any(dom in url for dom in _COURSE_DOMAINS):
        return False
    if any(sig in url for sig in _COURSE_URL_PATH_SIGNALS):
        return False

    # Location must be a target country/region (or unknown/empty)
    if not _is_target_location(location):
        return False

    # "Online Post" location: only keep if URL is from a trusted professional platform
    if location == "online post":
        if not any(platform in url for platform in _TRUSTED_ONLINE_PLATFORMS):
            return False

    return True


def filter_jobs(jobs: List[Dict]) -> List[Dict]:
    relevant = [j for j in jobs if is_relevant(j) and is_recent(j)]
    skipped = len(jobs) - len(relevant)
    if skipped:
        logger.info(f"Filter: {len(relevant)} relevant, {skipped} skipped")
    return relevant
