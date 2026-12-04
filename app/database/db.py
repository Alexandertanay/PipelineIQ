
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "pipelineiq.db"


def get_connection():
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    return connection


def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS job_telemetry (
                id INTEGER PRIMARY KEY AUTOINCREMENT,

                platform TEXT NOT NULL,
                repository TEXT NOT NULL,

                run_id TEXT NOT NULL,
                job_id TEXT NOT NULL,
                job_name TEXT NOT NULL,

                status TEXT NOT NULL,

                queued_at TEXT,
                started_at TEXT NOT NULL,
                completed_at TEXT,

                duration_seconds REAL,
                queue_seconds REAL,

                runner_name TEXT,

                cpu_avg_percent REAL,
                memory_peak_mb REAL,

                cache_hit INTEGER,

                created_at TEXT DEFAULT CURRENT_TIMESTAMP,

                UNIQUE(platform, run_id, job_id)
            )
        """)

        conn.commit()


def insert_job(job):
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO job_telemetry (
                platform,
                repository,
                run_id,
                job_id,
                job_name,
                status,
                queued_at,
                started_at,
                completed_at,
                duration_seconds,
                queue_seconds,
                runner_name,
                cpu_avg_percent,
                memory_peak_mb,
                cache_hit
            )
            VALUES (
                :platform,
                :repository,
                :run_id,
                :job_id,
                :job_name,
                :status,
                :queued_at,
                :started_at,
                :completed_at,
                :duration_seconds,
                :queue_seconds,
                :runner_name,
                :cpu_avg_percent,
                :memory_peak_mb,
                :cache_hit
            )
            ON CONFLICT(platform, run_id, job_id)
            DO UPDATE SET
                status = excluded.status,
                queued_at = excluded.queued_at,
                started_at = excluded.started_at,
                completed_at = excluded.completed_at,
                duration_seconds = excluded.duration_seconds,
                queue_seconds = excluded.queue_seconds,
                runner_name = excluded.runner_name,
                cpu_avg_percent = excluded.cpu_avg_percent,
                memory_peak_mb = excluded.memory_peak_mb,
                cache_hit = excluded.cache_hit
        """, job)

        conn.commit()


def get_jobs(limit=100):
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT *
            FROM job_telemetry
            ORDER BY id DESC
            LIMIT ?
        """, (limit,)).fetchall()

        return [dict(row) for row in rows]


def get_summary():
    with get_connection() as conn:
        row = conn.execute("""
            SELECT
                COUNT(*) AS total_jobs,

                SUM(
                    CASE WHEN completed_at IS NOT NULL
                    THEN 1 ELSE 0 END
                ) AS completed_jobs,

                SUM(
                    CASE WHEN status = 'success'
                    THEN 1 ELSE 0 END
                ) AS successful_jobs,

                SUM(
                    CASE WHEN status = 'failure'
                    THEN 1 ELSE 0 END
                ) AS failed_jobs,

                AVG(duration_seconds) AS avg_duration_seconds,

                AVG(queue_seconds) AS avg_queue_seconds

            FROM job_telemetry
        """).fetchone()

        result = dict(row)

        total = result["total_jobs"] or 0
        successful = result["successful_jobs"] or 0

        result["success_rate_percent"] = (
            round(successful / total * 100, 2)
            if total else 0
        )

        return result
