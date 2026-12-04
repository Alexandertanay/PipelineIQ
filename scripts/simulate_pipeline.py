
import requests

from datetime import datetime, timedelta, timezone


API_URL = "http://127.0.0.1:8000/api/v1/telemetry/jobs"

BASE_TIME = datetime.now(timezone.utc)

RUN_ID = "local-run-001"

JOBS = [
    {
        "id": "job-001",
        "name": "Source Checkout",
        "queue": 2,
        "duration": 10,
        "offset": 0,
        "cpu": 12,
        "memory": 120,
        "cache": True
    },
    {
        "id": "job-002",
        "name": "Backend Build",
        "queue": 4,
        "duration": 45,
        "offset": 12,
        "cpu": 68,
        "memory": 450,
        "cache": False
    },
    {
        "id": "job-003",
        "name": "Frontend Build",
        "queue": 3,
        "duration": 35,
        "offset": 12,
        "cpu": 54,
        "memory": 380,
        "cache": True
    },
    {
        "id": "job-004",
        "name": "Automated Tests",
        "queue": 5,
        "duration": 60,
        "offset": 60,
        "cpu": 82,
        "memory": 620,
        "cache": False
    },
    {
        "id": "job-005",
        "name": "Security Scan",
        "queue": 2,
        "duration": 25,
        "offset": 60,
        "cpu": 45,
        "memory": 300,
        "cache": True
    }
]


def send_job(job):

    queued_at = BASE_TIME + timedelta(
        seconds=job["offset"]
    )

    started_at = queued_at + timedelta(
        seconds=job["queue"]
    )

    completed_at = started_at + timedelta(
        seconds=job["duration"]
    )

    payload = {
        "platform": "local",
        "repository": "PipelineIQ/demo-application",

        "run_id": RUN_ID,
        "job_id": job["id"],
        "job_name": job["name"],

        "status": "success",

        "queued_at": queued_at.isoformat(),
        "started_at": started_at.isoformat(),
        "completed_at": completed_at.isoformat(),

        "runner_name": "local-runner",

        "cpu_avg_percent": job["cpu"],
        "memory_peak_mb": job["memory"],

        "cache_hit": job["cache"]
    }

    response = requests.post(
        API_URL,
        json=payload,
        timeout=10
    )

    response.raise_for_status()

    result = response.json()

    print(
        f"[SUCCESS] {job['name']} | "
        f"Duration: {result['duration_seconds']} sec | "
        f"Queue: {result['queue_seconds']} sec"
    )


def main():

    print("\nPipelineIQ Telemetry Simulator")
    print("=" * 45)

    for job in JOBS:
        send_job(job)

    print("\nAll telemetry events submitted.")


if __name__ == "__main__":
    main()
