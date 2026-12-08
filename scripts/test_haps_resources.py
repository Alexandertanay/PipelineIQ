
from app.scheduler.haps import run_haps


tasks = [
    {
        "id": "checkout",
        "duration": 10,
        "dependencies": [],
        "resources": {"cpu": 1, "memory": 1},
    },
    {
        "id": "backend_build",
        "duration": 30,
        "dependencies": ["checkout"],
        "resources": {"cpu": 3, "memory": 6},
    },
    {
        "id": "frontend_build",
        "duration": 20,
        "dependencies": ["checkout"],
        "resources": {"cpu": 2, "memory": 3},
    },
    {
        "id": "backend_tests",
        "duration": 25,
        "dependencies": ["backend_build"],
        "resources": {"cpu": 3, "memory": 6},
    },
    {
        "id": "frontend_tests",
        "duration": 15,
        "dependencies": ["frontend_build"],
        "resources": {"cpu": 1, "memory": 2},
    },
    {
        "id": "integration_tests",
        "duration": 20,
        "dependencies": ["backend_tests", "frontend_tests"],
        "resources": {"cpu": 4, "memory": 7},
    },
]

workers = [
    {"id": "worker-1", "cpu": 4, "memory": 8},
    {"id": "worker-2", "cpu": 2, "memory": 4},
]

result = run_haps(
    tasks,
    worker_configs=workers,
)

print("\n--- RESOURCE-AWARE HAPS RESULTS ---")
print("Algorithm:", result["algorithm"])
print("Workers:", result["workers"])
print("Tasks completed:", result["tasks_completed"])
print("Makespan:", result["makespan"], "seconds")

print("\n--- TASK ALLOCATIONS ---")

for item in result["schedule"]:
    print(
        f"{item['task_id']}: "
        f"{item['worker_id']} | "
        f"CPU: {item['cpu_required']}/"
        f"{item['worker_cpu_capacity']} | "
        f"RAM: {item['memory_required']}/"
        f"{item['worker_memory_capacity']} GB | "
        f"{item['start_time']}s - {item['finish_time']}s"
    )

# Verify all tasks completed.
assert result["tasks_completed"] == len(tasks)

# Verify every task fits its assigned worker.
for item in result["schedule"]:
    assert item["cpu_required"] <= item["worker_cpu_capacity"]
    assert item["memory_required"] <= item["worker_memory_capacity"]

# Verify dependencies are respected.
finish_times = {
    item["task_id"]: item["finish_time"]
    for item in result["schedule"]
}

start_times = {
    item["task_id"]: item["start_time"]
    for item in result["schedule"]
}

for task in tasks:
    for dependency in task["dependencies"]:
        assert start_times[task["id"]] >= finish_times[dependency]

print("\nAll resource-aware HAPS tests passed!")
