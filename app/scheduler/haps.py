
from statistics import median
from typing import Any

from app.scheduler.dag import analyze_dag
from app.scheduler.resources import (
    get_task_resources,
    get_worker_capacity,
    can_assign_task,
)


def predict_task_duration(
    task: dict[str, Any],
    history: list[dict[str, Any]],
    max_samples: int = 10,
) -> dict[str, Any]:
    """Predict duration using historical observations or a fallback."""

    task_id = task["id"]
    observations = []

    for record in history:
        if record.get("task_id") != task_id:
            continue

        try:
            duration = float(record.get("duration"))
        except (TypeError, ValueError):
            continue

        if duration > 0:
            observations.append(duration)

    observations = observations[-max_samples:]

    if observations:
        prediction = median(observations)
        source = "historical_median"
    else:
        prediction = float(task.get("duration", 0))
        source = "configured_fallback"

    if prediction <= 0:
        raise ValueError(
            f"Task '{task_id}' needs a positive duration "
            "or valid historical observations."
        )

    return {
        "task_id": task_id,
        "predicted_duration": round(prediction, 2),
        "prediction_source": source,
        "samples_used": len(observations),
    }


def run_haps(
    tasks: list[dict[str, Any]],
    workers: int = 2,
    worker_configs: list[dict[str, Any]] | None = None,
    history: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """
    Integrated HAPS prototype:
    - Historical duration prediction
    - Predicted-duration critical path
    - Critical-path-aware task priority
    - CPU and memory-aware worker assignment

    This function simulates scheduling; it does not execute CI jobs.
    """

    if not tasks:
        raise ValueError("At least one task is required.")

    if workers < 1:
        raise ValueError("Workers must be at least 1.")

    task_map = {task["id"]: task for task in tasks}

    if len(task_map) != len(tasks):
        raise ValueError("Task IDs must be unique.")

    history = history or []

    # Predict durations before calculating the critical path.
    predictions = [
        predict_task_duration(task, history)
        for task in tasks
    ]

    prediction_map = {
        item["task_id"]: item
        for item in predictions
    }

    predicted_tasks = []

    for task in tasks:
        predicted_task = dict(task)
        predicted_task["duration"] = prediction_map[
            task["id"]
        ]["predicted_duration"]
        predicted_tasks.append(predicted_task)

        # Validate resource requirements.
        get_task_resources(task)

    # Critical path is calculated using predicted durations.
    dag = analyze_dag(predicted_tasks)
    critical_path = set(dag["critical_path"])

    # Default worker capacities preserve the old workers= argument.
    if worker_configs is None:
        worker_configs = [
            {
                "id": f"worker-{index + 1}",
                "cpu": 4,
                "memory": 8,
            }
            for index in range(workers)
        ]

    if not worker_configs:
        raise ValueError("At least one worker is required.")

    worker_ids = [worker.get("id") for worker in worker_configs]

    if any(not worker_id for worker_id in worker_ids):
        raise ValueError("Every worker must have an id.")

    if len(set(worker_ids)) != len(worker_ids):
        raise ValueError("Worker IDs must be unique.")

    for worker in worker_configs:
        get_worker_capacity(worker)

    durations = {
        item["task_id"]: item["predicted_duration"]
        for item in predictions
    }

    completed = set()
    running = []
    schedule = []
    current_time = 0.0

    while len(completed) < len(tasks):

        # Mark finished tasks as complete.
        finished = [
            item for item in running
            if item["finish_time"] <= current_time
        ]

        for item in finished:
            completed.add(item["task_id"])

        running = [
            item for item in running
            if item["finish_time"] > current_time
        ]

        busy_workers = {
            item["worker_id"] for item in running
        }

        available_workers = [
            worker for worker in worker_configs
            if worker["id"] not in busy_workers
        ]

        running_ids = {
            item["task_id"] for item in running
        }

        # A task is ready only when all its dependencies are complete.
        ready_tasks = [
            task for task in tasks
            if task["id"] not in completed
            and task["id"] not in running_ids
            and all(
                dependency in completed
                for dependency in task.get("dependencies", [])
            )
        ]

        # Prioritize critical-path tasks, then longer predicted tasks.
        ready_tasks.sort(
            key=lambda task: (
                task["id"] in critical_path,
                durations[task["id"]],
            ),
            reverse=True,
        )

        # Assign compatible tasks to available workers.
        for task in ready_tasks:
            assigned_worker = None

            for worker in available_workers:
                if can_assign_task(task, worker):
                    assigned_worker = worker
                    break

            if assigned_worker is None:
                continue

            task_id = task["id"]
            task_resources = get_task_resources(task)
            worker_capacity = get_worker_capacity(assigned_worker)

            finish_time = current_time + durations[task_id]

            record = {
                "task_id": task_id,
                "worker": assigned_worker["id"],
                "worker_id": assigned_worker["id"],
                "start_time": round(current_time, 2),
                "finish_time": round(finish_time, 2),
                "duration": durations[task_id],
                "cpu_required": task_resources["cpu"],
                "memory_required": task_resources["memory"],
                "worker_cpu_capacity": worker_capacity["cpu"],
                "worker_memory_capacity": worker_capacity["memory"],
                "critical_path": task_id in critical_path,
            }

            schedule.append(record)
            running.append(record)
            available_workers.remove(assigned_worker)

        if len(completed) == len(tasks):
            break

        # Advance simulation to the next task completion.
        future_finish_times = [
            item["finish_time"]
            for item in running
            if item["finish_time"] > current_time
        ]

        if not future_finish_times:
            raise ValueError(
                "HAPS cannot schedule the remaining tasks. "
                "Check dependencies and worker resource capacities."
            )

        current_time = min(future_finish_times)

    makespan = max(
        (item["finish_time"] for item in schedule),
        default=0,
    )

    return {
        "algorithm": "HAPS-Integrated",
        "workers": len(worker_configs),
        "tasks_completed": len(completed),
        "makespan": round(makespan, 2),
        "critical_path": dag["critical_path"],
        "predictions": predictions,
        "schedule": schedule,
    }


