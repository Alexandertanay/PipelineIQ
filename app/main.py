
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import logging

from app.database.db import (
    init_db,
    insert_job,
    get_all_jobs,
    get_summary,
)

# --------------------------------------------------
# APPLICATION CONFIGURATION
# --------------------------------------------------

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("pipelineiq")

app = FastAPI(
    title="PipelineIQ API",
    description="Intelligent CI/CD Pipeline Monitoring and Optimization",
    version="1.0.0",
)

# --------------------------------------------------
# CORS CONFIGURATION
# --------------------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --------------------------------------------------
# DATABASE INITIALIZATION
# --------------------------------------------------

@app.on_event("startup")
def startup_event():
    try:
        init_db()
        logger.info("PipelineIQ database initialized successfully")
    except Exception as exc:
        logger.exception("Database initialization failed")
        raise RuntimeError("Could not initialize PipelineIQ database") from exc


# --------------------------------------------------
# TELEMETRY SCHEMA
# --------------------------------------------------

class JobTelemetry(BaseModel):
    job_name: str
    platform: Optional[str] = "local"
    status: str
    runner: Optional[str] = "local-runner"

    start_time: str
    end_time: Optional[str] = None

    duration: Optional[float] = None
    queue_time: Optional[float] = None

    cpu_usage: Optional[float] = None
    memory_usage: Optional[float] = None
    cache_hit: Optional[bool] = False


# --------------------------------------------------
# BASIC ROUTES
# --------------------------------------------------

@app.get("/")
def root():
    return {
        "message": "Welcome to PipelineIQ API",
        "version": "1.0.0",
        "status": "running",
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "PipelineIQ",
    }


# --------------------------------------------------
# CREATE TELEMETRY JOB
# --------------------------------------------------

@app.post("/api/v1/telemetry/jobs")
def create_job(job: JobTelemetry):
    try:
        job_data = job.model_dump()

        insert_job(job_data)

        logger.info("Telemetry received for job: %s", job.job_name)

        return {
            "message": "Job telemetry recorded successfully",
            "job": job_data,
        }

    except Exception as exc:
        logger.exception("Failed to insert telemetry")
        raise HTTPException(
            status_code=500,
            detail="Failed to save job telemetry",
        ) from exc


# --------------------------------------------------
# GET ALL JOBS
# --------------------------------------------------

@app.get("/api/v1/telemetry/jobs")
def read_jobs():
    try:
        jobs = get_all_jobs()

        return {
            "total": len(jobs),
            "jobs": jobs,
        }

    except Exception as exc:
        logger.exception("Failed to retrieve jobs")
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve job telemetry",
        ) from exc


# --------------------------------------------------
# GET PIPELINE SUMMARY
# --------------------------------------------------

@app.get("/api/v1/telemetry/summary")
def read_summary():
    try:
        summary = get_summary()

        return {
            "summary": summary,
        }

    except Exception as exc:
        logger.exception("Failed to retrieve summary")
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve pipeline summary",
        ) from exc

