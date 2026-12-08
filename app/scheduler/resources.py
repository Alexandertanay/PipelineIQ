
from typing import Any


def get_task_resources(task: dict[str, Any]) -> dict[str, float]:
    """Return validated CPU and memory requirements for a task."""

    resources = task.get("resources", {})

    cpu = float(resources.get("cpu", 1))
    memory = float(resources.get("memory", 1))

    if cpu <= 0 or memory <= 0:
        raise ValueError(
            f"Task '{task.get('id')}' must have positive CPU and memory requirements."
        )

    return {"cpu": cpu, "memory": memory}


def get_worker_capacity(worker: dict[str, Any]) -> dict[str, float]:
    """Return validated worker CPU and memory capacity."""

    cpu = float(worker.get("cpu", 0))
    memory = float(worker.get("memory", 0))

    if cpu <= 0 or memory <= 0:
        raise ValueError("Worker CPU and memory capacities must be positive.")

    return {"cpu": cpu, "memory": memory}


def can_assign_task(
    task: dict[str, Any],
    worker: dict[str, Any],
    allocated: dict[str, float] | None = None,
) -> bool:
    """Check whether a worker has enough remaining resources."""

    required = get_task_resources(task)
    capacity = get_worker_capacity(worker)
    allocated = allocated or {"cpu": 0, "memory": 0}

    available_cpu = capacity["cpu"] - allocated["cpu"]
    available_memory = capacity["memory"] - allocated["memory"]

    return (
        required["cpu"] <= available_cpu
        and required["memory"] <= available_memory
    )
