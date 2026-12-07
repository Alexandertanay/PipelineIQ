
from collections import defaultdict, deque
from typing import Any


def analyze_dag(tasks: list[dict[str, Any]]) -> dict[str, Any]:
    """
    Analyze a pipeline DAG.

    Each task contains:
        id: Unique task identifier
        duration: Estimated execution time in seconds
        dependencies: List of prerequisite task IDs
    """

    if not tasks:
        raise ValueError("Pipeline must contain at least one task")

    task_map = {}

    for task in tasks:
        task_id = task["id"]

        if task_id in task_map:
            raise ValueError(f"Duplicate task ID: {task_id}")

        duration = float(task["duration"])

        if duration < 0:
            raise ValueError(f"Negative duration for task: {task_id}")

        task_map[task_id] = {
            "id": task_id,
            "duration": duration,
            "dependencies": task.get("dependencies", [])
        }

    # Build graph
    in_degree = {task_id: 0 for task_id in task_map}
    successors = defaultdict(list)

    for task_id, task in task_map.items():
        for dependency in task["dependencies"]:

            if dependency not in task_map:
                raise ValueError(
                    f"Unknown dependency {dependency} for {task_id}"
                )

            if dependency == task_id:
                raise ValueError(f"Task cannot depend on itself: {task_id}")

            successors[dependency].append(task_id)
            in_degree[task_id] += 1

    # Topological sorting using Kahn's algorithm
    queue = deque(
        task_id
        for task_id, degree in in_degree.items()
        if degree == 0
    )

    topological_order = []

    while queue:
        current = queue.popleft()
        topological_order.append(current)

        for next_task in successors[current]:
            in_degree[next_task] -= 1

            if in_degree[next_task] == 0:
                queue.append(next_task)

    if len(topological_order) != len(task_map):
        raise ValueError("Cycle detected in pipeline dependencies")

    # Calculate earliest start and finish times
    earliest_start = {}
    earliest_finish = {}
    previous_task = {}

    for task_id in topological_order:
        dependencies = task_map[task_id]["dependencies"]

        if dependencies:
            critical_dependency = max(
                dependencies,
                key=lambda dep: earliest_finish[dep]
            )

            earliest_start[task_id] = earliest_finish[
                critical_dependency
            ]
            previous_task[task_id] = critical_dependency
        else:
            earliest_start[task_id] = 0.0

        earliest_finish[task_id] = (
            earliest_start[task_id]
            + task_map[task_id]["duration"]
        )

    # Find the critical path
    final_task = max(
        earliest_finish,
        key=earliest_finish.get
    )

    critical_path = []
    current = final_task

    while current is not None:
        critical_path.append(current)
        current = previous_task.get(current)

    critical_path.reverse()

    # Identify tasks that are ready at the beginning
    ready_tasks = [
        task_id
        for task_id, task in task_map.items()
        if not task["dependencies"]
    ]

    return {
        "topological_order": topological_order,
        "ready_tasks": ready_tasks,
        "earliest_start": earliest_start,
        "earliest_finish": earliest_finish,
        "critical_path": critical_path,
        "critical_path_duration": earliest_finish[final_task]
    }
