
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Query

from app.database.db import (
    init_db,
    insert_job,
    get_jobs,
    get_summary
)

from app.telemetry.schemas import JobTelemetry


@asynccontextmanager
async def lifespan(app: FastAPI):

    init_db()

    print("PipelineIQ database initialized")
    print("PipelineIQ telemetry service started")

    yield


app = FastAPI(
    title="PipelineIQ",
    description=(
        "Intelligent CI/CD Pipeline Telemetry "
        "and Optimization Research Platform"
    ),
    version="0.1.0",
    lifespan=lifespan
)


@app.get("/")
def root():

    return {
        "application": "PipelineIQ",
        "version": "0.1.0",
        "status": "running",
        "module": "telemetry"
    }


@app.get("/health")
def health():

    return {
        "status": "healthy"
    }


@app.post("/api/v1/telemetry/jobs")
def collect_telemetry(data: JobTelemetry):

    try:
        record = data.to_record()

        insert_job(record)

        return {
            "message": "Telemetry recorded successfully",
            "job_id": data.job_id,
            "duration_seconds": record["duration_seconds"],
            "queue_seconds": record["queue_seconds"]
        }

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


@app.get("/api/v1/telemetry/jobs")
def list_telemetry(
    limit: int = Query(default=100, ge=1, le=1000)
):

    return {
        "jobs": get_jobs(limit),
        "count": len(get_jobs(limit))
    }


@app.get("/api/v1/telemetry/summary")
def telemetry_summary():

    return get_summary()
