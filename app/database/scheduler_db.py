
import json
import sqlite3
import uuid

from pathlib import Path
from typing import Any


BASE_DIR = Path(__file__).resolve().parents[2]
DB_PATH = BASE_DIR / "app" / "database" / "pipelineiq.db"


def get_scheduler_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_scheduler_db():
    with get_scheduler_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS scheduler_runs (
                id TEXT PRIMARY KEY,
                workers INTEGER NOT NULL,
                tasks_count INTEGER NOT NULL,
                makespan REAL NOT NULL,
                tasks_json TEXT NOT NULL,
                result_json TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.commit()


def save_scheduler_run(
    workers: int,
    tasks: list[dict[str, Any]],
    result: dict[str, Any]
) -> str:

    run_id = str(uuid.uuid4())

    with get_scheduler_connection() as connection:
        connection.execute(
            """
            INSERT INTO scheduler_runs (
                id,
                workers,
                tasks_count,
                makespan,
                tasks_json,
                result_json
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                run_id,
                workers,
                len(tasks),
                result["makespan"],
                json.dumps(tasks),
                json.dumps(result)
            )
        )

        connection.commit()

    return run_id


def get_scheduler_runs():
    with get_scheduler_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, workers, tasks_count, makespan, created_at
            FROM scheduler_runs
            ORDER BY created_at DESC
            """
        ).fetchall()

    return [dict(row) for row in rows]


def get_scheduler_run(run_id: str):
    with get_scheduler_connection() as connection:
        row = connection.execute(
            """
            SELECT *
            FROM scheduler_runs
            WHERE id = ?
            """,
            (run_id,)
        ).fetchone()

    if row is None:
        return None

    record = dict(row)
    record["tasks"] = json.loads(record.pop("tasks_json"))
    record["result"] = json.loads(record.pop("result_json"))

    return record
