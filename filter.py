"""
Relevance filter for Lachin Guluyev — CGI Artist / 3D Visualization Artist.

Rule: Job title must match at least one ROLE keyword.
      Software keywords (corona, unreal...) ONLY count if a role keyword
      is also present — so "3ds Max Operator" is rejected but
      "Corona Renderer / Architectural CGI Artist" is accepted.
"""

from typing import Dict, List
import logging

logger = logging.getLogger(__name__)

# Strong role signals — any one of these is enough on its own
ROLE_KEYWORDS = [
    "cgi artist",
    "cgi ",
    "visuali",           # visualizer / visualization / visualisation / specialist
    "archviz",
    "arch viz",
    "architectural render",
    "architectural visual",
    "3d render",
    "3d visual",
    "3d artist",
    "3d anim",
    "rendering artist",
    "render artist",
    "lighting artist",
    "lookdev",
    "look dev",
    "real-time artist",
    "realtime artist",
    "unreal engine artist",
    "unreal artist",
    "corona artist",
    "corona renderer artist",
    "vray artist",
    "v-ray artist",
    "vray render",
    "v-ray render",
    "corona render",
    "rendering specialist",
    "visualization specialist",
    "vis specialist",
    "3d visualiser",       # British spelling
    "cgi visualization",
    "3ds max corona",
    "3ds max unreal",
    "3ds max vray",
    "3ds max v-ray",
]

# Blocklist — even if role keyword matches, skip these
BLOCKLIST = [
    "software engineer",
    "software developer",
    "web developer",
    "frontend",
    "backend",
    "fullstack",
    "full stack",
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
    "bim",
    "revit",
]


def is_relevant(job: Dict) -> bool:
    title = job.get("title", "").lower()

    # Must match at least one role keyword
    if not any(kw in title for kw in ROLE_KEYWORDS):
        return False

    # Must not match any blocklist keyword
    if any(kw in title for kw in BLOCKLIST):
        return False

    return True


def filter_jobs(jobs: List[Dict]) -> List[Dict]:
    relevant = [j for j in jobs if is_relevant(j)]
    skipped = len(jobs) - len(relevant)
    if skipped:
        logger.info(f"Filter: {len(relevant)} relevant, {skipped} skipped")
    return relevant
