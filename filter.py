"""
Relevance filter for Lachin Guluyev — CGI Artist / 3D Visualization Artist.
Keeps only jobs whose title contains at least one MUST_HAVE keyword
and none of the BLOCKLIST keywords.
"""

from typing import Dict, List
import logging

logger = logging.getLogger(__name__)

# At least ONE of these must appear in the job title
MUST_HAVE = [
    "3d",
    "cgi",
    "visuali",        # visualizer / visualization / visualisation
    "visualis",
    "render",         # renderer / rendering
    "architectural",
    "archviz",
    "arch viz",
    "corona",
    "vray",
    "v-ray",
    "3ds max",
    "unreal",
    "real-time artist",
    "realtime artist",
    "lighting artist",
    "look dev",
    "lookdev",
    "arch anim",
]

# If ANY of these appear in the title → skip
BLOCKLIST = [
    "software engineer",
    "software developer",
    "web developer",
    "frontend",
    "backend",
    "fullstack",
    "data analyst",
    "data scientist",
    "machine learning",
    "devops",
    "accountant",
    "accounting",
    "marketing",
    "sales",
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
]


def is_relevant(job: Dict) -> bool:
    title = job.get("title", "").lower()

    if not any(kw in title for kw in MUST_HAVE):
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
