import sqlite3
from datetime import datetime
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
            conn.execute("""
                CREATE TABLE IF NOT EXISTS heartbeat (
                    date TEXT PRIMARY KEY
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

    def should_send_heartbeat(self) -> bool:
        """Return True if no heartbeat was recorded today."""
        today = datetime.now().strftime("%Y-%m-%d")
        with sqlite3.connect(self.db_path) as conn:
            result = conn.execute(
                "SELECT date FROM heartbeat WHERE date = ?", (today,)
            ).fetchone()
            return result is None

    def mark_heartbeat_sent(self):
        today = datetime.now().strftime("%Y-%m-%d")
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT OR IGNORE INTO heartbeat (date) VALUES (?)", (today,)
            )
            conn.commit()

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
