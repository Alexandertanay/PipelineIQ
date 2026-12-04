
import sqlite3
import os
from datetime import datetime

DATABASE_PATH = os.path.join(
    os.path.dirname(__file__),
    "pipelineiq.db"
)


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS jobs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                job_name TEXT NOT NULL,
                platform TEXT,
                status TEXT NOT NULL,
                runner TEXT,
                start_time TEXT,
                end_time TEXT,
                duration REAL,
                queue_time REAL,
                cpu_usage REAL,
                memory_usage REAL,
                cache_hit BOOLEAN DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()


def insert_job(job_data):
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO jobs (
                job_name,
                platform,
                status,
                runner,
                start_time,
                end_time,
                duration,
                queue_time,
                cpu_usage,
                memory_usage,
                cache_hit
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            job_data.get("job_name"),
            job_data.get("platform"),
            job_data.get("status"),
            job_data.get("runner"),
            job_data.get("start_time"),
            job_data.get("end_time"),
            job_data.get("duration"),
            job_data.get("queue_time"),
            job_data.get("cpu_usage"),
            job_data.get("memory_usage"),
            job_data.get("cache_hit", False),
        ))
        conn.commit()


def get_all_jobs():
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT * FROM jobs ORDER BY id DESC
        """).fetchall()

        return [dict(row) for row in rows]


def get_summary():
    with get_connection() as conn:
        row = conn.execute("""
            SELECT
                COUNT(*) AS total_jobs,
                SUM(CASE WHEN LOWER(status) IN
                    ('success', 'passed', 'completed')
                    THEN 1 ELSE 0 END) AS successful_jobs,
                SUM(CASE WHEN LOWER(status) IN
                    ('failed', 'failure', 'error')
                    THEN 1 ELSE 0 END) AS failed_jobs,
                AVG(duration) AS avg_duration,
                AVG(queue_time) AS avg_queue_time
            FROM jobs
        """).fetchone()

        result = dict(row)

        for key, value in result.items():
            if value is None:
                result[key] = 0

        total = result["total_jobs"]
        result["success_rate"] = (
            result["successful_jobs"] / total * 100
            if total else 0
        )

        return result

