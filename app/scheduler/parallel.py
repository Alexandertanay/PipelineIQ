
import heapq
from typing import Any

from app.scheduler.dag import analyze_dag


def simulate_parallel_schedule(
    tasks: list[dict[str, Any]],
    workers: int = 2
) -> dict[str, Any]:
    """
    Simulate DAG execution with a fixed number of workers.

    Tasks start only after all their dependencies finish.
    Independent tasks can execute simultaneously.
    """

    if workers < 1:
        raise ValueError("Worker count must be at least 1")

    # Validate the DAG and obtain a valid task order
    dag_result = analyze_dag(tasks)
    topological_order = dag_result["topological_order"]

    task_map = {task["id"]: task for task in tasks}

    completed = set()
    scheduled = set()
    execution_records = []

    # Available worker IDs
    available_workers = list(range(1, workers + 1))

    # Running tasks: (finish_time, worker_id, task_id)
    running = []

    current_time = 0.0

    while len(completed) < len(tasks):

        # Find tasks whose dependencies are all complete
        ready_tasks = [
            task_id
            for task_id in topological_order
            if task_id not in scheduled
            and set(task_map[task_id].get("dependencies", []))
            .issubset(completed)
        ]

        # Schedule ready tasks while workers are available
        while ready_tasks and available_workers:

            task_id = ready_tasks.pop(0)
            worker_id = available_workers.pop(0)

            duration = float(task_map[task_id]["duration"])
            start_time = current_time
            finish_time = start_time + duration

            heapq.heappush(
                running,
                (finish_time, worker_id, task_id)
            )

            execution_records.append({
                "task_id": task_id,
                "worker": worker_id,
                "start_time": start_time,
                "finish_time": finish_time,
                "duration": duration
            })

            scheduled.add(task_id)

        # If no task is running but tasks remain, something is wrong
        if not running:
            raise RuntimeError(
                "Scheduler cannot make progress. Check dependencies."
            )

        # Advance time to the next completed task
        next_finish_time = running[0][0]
        current_time = next_finish_time

        # Complete every task finishing at this time
        while running and running[0][0] == current_time:

            finish_time, worker_id, task_id = heapq.heappop(running)

            completed.add(task_id)
            available_workers.append(worker_id)
            available_workers.sort()

    execution_records.sort(
        key=lambda record: (
            record["start_time"],
            record["worker"],
            record["task_id"]
        )
    )

    return {
        "workers": workers,
        "schedule": execution_records,
        "execution_order": [
            record["task_id"] for record in execution_records
        ],
        "makespan": current_time,
        "tasks_completed": len(completed)
    }
