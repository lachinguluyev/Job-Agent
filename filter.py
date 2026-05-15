"""
Relevance filter — Lachin Guluyev (CGI Artist / 3D Visualization Artist).
Job title must match at least ONE role keyword and NONE of the blocklist.
"""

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


def is_relevant(job: Dict) -> bool:
    title = job.get("title", "").lower()
    if not any(kw in title for kw in ROLE_KEYWORDS):
        return False
    if any(kw in title for kw in BLOCKLIST):
        return False
    return True


def filter_jobs(jobs: List[Dict]) -> List[Dict]:
    relevant = [j for j in jobs if is_relevant(j)]
    skipped = len(jobs) - len(relevant)
    if skipped:
        logger.info(f"Filter: {len(relevant)} relevant, {skipped} skipped")
    return relevant
