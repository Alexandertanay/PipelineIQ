
from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, Field, model_validator


class JobTelemetry(BaseModel):

    platform: Literal[
        "github_actions",
        "jenkins",
        "local"
    ]

    repository: str

    run_id: str
    job_id: str
    job_name: str

    status: Literal[
        "queued",
        "in_progress",
        "success",
        "failure",
        "cancelled"
    ]

    queued_at: datetime | None = None

    started_at: datetime | None = None
    completed_at: datetime | None = None

    runner_name: str | None = None

    cpu_avg_percent: float | None = Field(
        default=None,
        ge=0,
        le=100
    )

    memory_peak_mb: float | None = Field(
        default=None,
        ge=0
    )

    cache_hit: bool | None = None

    @model_validator(mode="after")
    def validate_timestamps(self):

        if self.status in ("success", "failure", "cancelled"):
            if self.started_at is None or self.completed_at is None:
                raise ValueError(
                    "Completed jobs require started_at and completed_at"
                )

        if self.completed_at and not self.started_at:
            raise ValueError(
                "completed_at requires started_at"
            )

        if self.queued_at and self.started_at:
            if self.started_at < self.queued_at:
                raise ValueError(
                    "started_at cannot precede queued_at"
                )

        if self.started_at and self.completed_at:
            if self.completed_at < self.started_at:
                raise ValueError(
                    "completed_at cannot precede started_at"
                )

        return self

    def to_record(self):

        duration = None
        queue_time = None

        if self.started_at and self.completed_at:
            duration = (
                self.completed_at - self.started_at
            ).total_seconds()

        if self.queued_at and self.started_at:
            queue_time = (
                self.started_at - self.queued_at
            ).total_seconds()

        return {
            "platform": self.platform,
            "repository": self.repository,
            "run_id": self.run_id,
            "job_id": self.job_id,
            "job_name": self.job_name,
            "status": self.status,

            "queued_at": (
                self.queued_at.isoformat()
                if self.queued_at else None
            ),

            "started_at": (
                self.started_at.isoformat()
                if self.started_at else None
            ),

            "completed_at": (
                self.completed_at.isoformat()
                if self.completed_at else None
            ),

            "duration_seconds": duration,
            "queue_seconds": queue_time,

            "runner_name": self.runner_name,

            "cpu_avg_percent": self.cpu_avg_percent,
            "memory_peak_mb": self.memory_peak_mb,

            "cache_hit": (
                int(self.cache_hit)
                if self.cache_hit is not None
                else None
            )
        }
