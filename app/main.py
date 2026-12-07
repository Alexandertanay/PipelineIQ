
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# Existing telemetry database functions
from app.database.db import (
    init_db,
    insert_job,
    get_all_jobs,
    get_summary
)

# Scheduler database functions
from app.database.scheduler_db import (
    init_scheduler_db,
    save_scheduler_run,
    get_scheduler_runs,
    get_scheduler_run
)

# DAG and parallel scheduling engine
from app.scheduler.parallel import simulate_parallel_schedule


# --------------------------------------------------
# APPLICATION INITIALIZATION
# --------------------------------------------------

app = FastAPI(
    title="PipelineIQ API",
    description="CI/CD Pipeline Telemetry and Intelligent Scheduling Platform",
    version="1.0.0"
)


# --------------------------------------------------
# CORS CONFIGURATION
# --------------------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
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
    init_db()
    init_scheduler_db()


# --------------------------------------------------
# REQUEST MODELS
# --------------------------------------------------

class JobTelemetry(BaseModel):
    job_name: str
    platform: str
    status: str
    runner: str
    start_time: str
    end_time: str
    duration: float
    queue_time: float = 0.0
    cpu_usage: float = 0.0
    memory_usage: float = 0.0
    cache_hit: bool = False


class SchedulerRequest(BaseModel):
    tasks: list[dict[str, Any]]
    workers: int = Field(default=2, ge=1, le=32)


# --------------------------------------------------
# GENERAL ROUTES
# --------------------------------------------------

@app.get("/")
def root():
    return {
        "message": "Welcome to PipelineIQ API",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "PipelineIQ Backend"
    }


# --------------------------------------------------
# TELEMETRY ROUTES
# --------------------------------------------------

@app.post("/api/v1/telemetry/jobs")
def create_job(job: JobTelemetry):

    try:
        insert_job(job.model_dump())

        return {
            "success": True,
            "message": "Job telemetry recorded successfully"
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to save telemetry: {str(error)}"
        )


@app.get("/api/v1/telemetry/jobs")
def list_jobs():
    return get_all_jobs()


@app.get("/api/v1/telemetry/summary")
def telemetry_summary():
    return get_summary()


# --------------------------------------------------
# DAG / PARALLEL SCHEDULER ROUTES
# --------------------------------------------------

@app.post("/api/v1/scheduler/run")
def run_pipeline_scheduler(request: SchedulerRequest):

    try:
        result = simulate_parallel_schedule(
            tasks=request.tasks,
            workers=request.workers
        )

        run_id = save_scheduler_run(
            workers=request.workers,
            tasks=request.tasks,
            result=result
        )

        return {
            "success": True,
            "message": "Pipeline scheduling completed",
            "run_id": run_id,
            "workers": request.workers,
            "tasks_count": len(request.tasks),
            "makespan": result["makespan"],
            "tasks_completed": result["tasks_completed"],
            "execution_order": result["execution_order"],
            "schedule": result["schedule"]
        }

    except (ValueError, KeyError, TypeError) as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Scheduler execution failed: {str(error)}"
        )


# --------------------------------------------------
# SCHEDULER HISTORY ROUTES
# --------------------------------------------------

@app.get("/api/v1/scheduler/runs")
def list_scheduler_runs():

    return {
        "runs": get_scheduler_runs()
    }


@app.get("/api/v1/scheduler/runs/{run_id}")
def read_scheduler_run(run_id: str):

    result = get_scheduler_run(run_id)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Scheduler run not found"
        )

    return result


# --------------------------------------------------
# END OF APPLICATION
# --------------------------------------------------


