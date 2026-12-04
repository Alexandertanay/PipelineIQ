
# PipelineIQ

Intelligent CI/CD Pipeline Optimization Platform.

## Research Objective

Develop a hybrid machine learning and DAG-based
scheduler to optimize CI/CD execution time,
resource utilization and pipeline reliability.

## Current Module

Milestone 1: CI/CD Telemetry Collector

## Technology Stack

- Python
- FastAPI
- SQLite
- Pydantic
- Uvicorn
- Requests

## Current Features

- Job telemetry ingestion
- Execution duration calculation
- Queue time calculation
- CPU and memory metric collection
- Cache hit/miss tracking
- Pipeline execution history
- Aggregated performance metrics
- Local pipeline simulation

## Run Locally

```powershell
pip install -r requirements.txt

python -m uvicorn app.main:app --reload
```

## API Documentation

http://127.0.0.1:8000/docs

## Research Project

PipelineIQ Research Initiative
