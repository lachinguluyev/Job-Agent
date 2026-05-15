import sqlite3
from typing import List, Dict


class Database:
    def __init__(self, db_path: str = "jobs.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS seen_jobs (
                    id TEXT PRIMARY KEY,
                    title TEXT,
                    company TEXT,
                    location TEXT,
                    url TEXT,
                    platform TEXT,
                    found_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()

    def is_new_job(self, job_id: str) -> bool:
        with sqlite3.connect(self.db_path) as conn:
            result = conn.execute(
                "SELECT id FROM seen_jobs WHERE id = ?", (job_id,)
            ).fetchone()
            return result is None

    def filter_new_jobs(self, jobs: List[Dict]) -> List[Dict]:
        return [job for job in jobs if self.is_new_job(job["id"])]

    def save_jobs(self, jobs: List[Dict]):
        with sqlite3.connect(self.db_path) as conn:
            for job in jobs:
                try:
                    conn.execute(
                        "INSERT OR IGNORE INTO seen_jobs (id, title, company, location, url, platform) VALUES (?, ?, ?, ?, ?, ?)",
                        (
                            job["id"],
                            job["title"],
                            job["company"],
                            job["location"],
                            job["url"],
                            job["platform"],
                        ),
                    )
                except Exception:
                    pass
            conn.commit()
