"""
Relevance filter — Lachin Guluyev (CGI Artist / 3D Visualization Artist).
Job title must match at least ONE role keyword and NONE of the blocklist.
Date filter rejects anything posted before April 2026.
"""

import re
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
    "vis specialist",
    "rendering artist",
    "render artist",
    "rendering specialist",
    "3d render",
    "3d artist",
    "3d anim",
    # Software-specific roles
    "unreal engine artist",
    "unreal artist",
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
    # Other relevant titles
    "lighting artist",
    "lookdev",
    "look dev",
    "real-time artist",
    "realtime artist",
    "real time artist",
    # German equivalents
    "architekturvisualisier",   # Architekturvisualisierung / -visualisierer
    "visualisierungsk",         # Visualisierungskünstler
    "visualisierung",           # 3D-Visualisierung
    "3d-artist",
    "3d artist",
    "cgi-artist",
    "renderkünstler",
    "rendering-artist",
    "visualisierungsspezialist",
    "archviz artist",
    "architectural visualizer",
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


# Years considered too old (anything before 2026)
_OLD_YEAR_RE = re.compile(r'\b(201\d|202[0-5])\b')
# "2 months ago", "3 months ago", etc. → older than April
_MONTHS_AGO_RE = re.compile(r'(\d+)\s*month', re.IGNORECASE)


def is_recent(job: Dict) -> bool:
    """Return False if date_posted clearly shows the job is from before April 2026."""
    date = str(job.get("date_posted", "") or "").strip().lower()
    if not date or date in ("nan", "none", "nat", ""):
        return True  # No date info — can't tell, allow through

    # Reject if date contains a year that's 2025 or earlier
    if _OLD_YEAR_RE.search(date):
        return False

    # Reject relative dates like "2 months ago" (= March or older)
    m = _MONTHS_AGO_RE.search(date)
    if m and int(m.group(1)) >= 2:
        return False

    return True


def is_relevant(job: Dict) -> bool:
    title = job.get("title", "").lower()
    if not any(kw in title for kw in ROLE_KEYWORDS):
        return False
    if any(kw in title for kw in BLOCKLIST):
        return False
    return True


def filter_jobs(jobs: List[Dict]) -> List[Dict]:
    relevant = [j for j in jobs if is_relevant(j) and is_recent(j)]
    skipped = len(jobs) - len(relevant)
    if skipped:
        logger.info(f"Filter: {len(relevant)} relevant, {skipped} skipped")
    return relevant
