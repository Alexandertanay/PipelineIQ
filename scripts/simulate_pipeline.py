
import requests
from datetime import datetime, timedelta, timezone
import time

API_URL = "http://127.0.0.1:8000/api/v1/telemetry/jobs"

PIPELINE_JOBS = [
    {
        "job_name": "Source Checkout",
        "duration": 10,
        "queue_time": 2,
        "status": "success",
        "cpu_usage": 12.5,
        "memory_usage": 18.0,
    },
    {
        "job_name": "Backend Build",
        "duration": 45,
        "queue_time": 4,
        "status": "success",
        "cpu_usage": 65.2,
        "memory_usage": 52.0,
    },
    {
        "job_name": "Frontend Build",
        "duration": 35,
        "queue_time": 3,
        "status": "success",
        "cpu_usage": 48.5,
        "memory_usage": 42.0,
    },
    {
        "job_name": "Automated Tests",
        "duration": 60,
        "queue_time": 5,
        "status": "success",
        "cpu_usage": 78.0,
        "memory_usage": 68.0,
    },
    {
        "job_name": "Security Scan",
        "duration": 25,
        "queue_time": 2,
        "status": "success",
        "cpu_usage": 35.0,
        "memory_usage": 30.0,
    },
]


def send_job(job, index):
    end_time = datetime.now(timezone.utc)
    start_time = end_time - timedelta(seconds=job["duration"])

    payload = {
        "job_name": job["job_name"],
        "platform": "simulation",
        "status": job["status"],
        "runner": "pipelineiq-local-runner",
        "start_time": start_time.isoformat(),
        "end_time": end_time.isoformat(),
        "duration": float(job["duration"]),
        "queue_time": float(job["queue_time"]),
        "cpu_usage": float(job["cpu_usage"]),
        "memory_usage": float(job["memory_usage"]),
        "cache_hit": False,
    }

    print(f"\n[{index}/5] Sending: {job['job_name']}")

    try:
        response = requests.post(
            API_URL,
            json=payload,
            timeout=10
        )

        print("Status:", response.status_code)

        if response.ok:
            print("Result: Successfully recorded")
            return True

        print("API Error:", response.text)
        return False

    except requests.exceptions.RequestException as error:
        print("Connection Error:", error)
        return False


def main():
    print("=" * 50)
    print("        PIPELINEIQ TELEMETRY SIMULATOR")
    print("=" * 50)

    try:
        health = requests.get(
            "http://127.0.0.1:8000/health",
            timeout=5
        )
        health.raise_for_status()
        print("\nBackend connection: OK")

    except requests.exceptions.RequestException as error:
        print("\nBackend is not reachable.")
        print("Start FastAPI before running this script.")
        print("Error:", error)
        return

    successful = 0

    for index, job in enumerate(PIPELINE_JOBS, start=1):
        if send_job(job, index):
            successful += 1

        time.sleep(0.3)

    print("\n" + "=" * 50)
    print("SIMULATION COMPLETED")
    print(f"Successfully uploaded: {successful}/5")
    print(f"Failed uploads: {5 - successful}")
    print("=" * 50)

    if successful:
        try:
            response = requests.get(
                "http://127.0.0.1:8000/api/v1/telemetry/jobs",
                timeout=5
            )
            response.raise_for_status()

            data = response.json()
            print("\nTotal jobs in database:", data.get("total", 0))

        except requests.exceptions.RequestException as error:
            print("\nCould not verify database records:", error)


if __name__ == "__main__":
    main()

