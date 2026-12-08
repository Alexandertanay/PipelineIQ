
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

# Synthetic historical observations for testing only.
history = [
    {"task_id": "backend_build", "duration": 40},
    {"task_id": "backend_build", "duration": 42},
    {"task_id": "backend_build", "duration": 44},

    {"task_id": "frontend_build", "duration": 16},
    {"task_id": "frontend_build", "duration": 18},
    {"task_id": "frontend_build", "duration": 20},

    {"task_id": "backend_tests", "duration": 30},
    {"task_id": "backend_tests", "duration": 32},
    {"task_id": "backend_tests", "duration": 34},
]

workers = [
    {"id": "worker-1", "cpu": 4, "memory": 8},
    {"id": "worker-2", "cpu": 2, "memory": 4},
]

result = run_haps(
    tasks,
    worker_configs=workers,
    history=history,
)

print("\n========== INTEGRATED HAPS ==========")
print("Algorithm:", result["algorithm"])
print("Tasks completed:", result["tasks_completed"])
print("Workers:", result["workers"])
print("Makespan:", result["makespan"], "seconds")

print("\n--- DURATION PREDICTIONS ---")

for prediction in result["predictions"]:
    print(
        prediction["task_id"],
        "| Predicted:", prediction["predicted_duration"],
        "| Source:", prediction["prediction_source"],
        "| Samples:", prediction["samples_used"],
    )

print("\n--- EXECUTION SCHEDULE ---")

for item in result["schedule"]:
    print(
        item["task_id"],
        "|", item["worker_id"],
        "|", item["start_time"], "-", item["finish_time"],
        "| Critical:", item["critical_path"],
    )

# Validate task completion.
assert result["tasks_completed"] == len(tasks)

# Validate historical prediction.
predictions = {
    item["task_id"]: item
    for item in result["predictions"]
}

assert predictions["backend_build"]["predicted_duration"] == 42
assert predictions["frontend_build"]["predicted_duration"] == 18
assert predictions["backend_tests"]["predicted_duration"] == 32

# Validate cold-start fallback.
assert predictions["checkout"]["prediction_source"] == "configured_fallback"

# Validate worker capacities.
for item in result["schedule"]:
    assert item["cpu_required"] <= item["worker_cpu_capacity"]
    assert item["memory_required"] <= item["worker_memory_capacity"]

# Validate dependency ordering.
task_map = {task["id"]: task for task in tasks}
start_times = {
    item["task_id"]: item["start_time"]
    for item in result["schedule"]
}
finish_times = {
    item["task_id"]: item["finish_time"]
    for item in result["schedule"]
}

for task in tasks:
    for dependency in task["dependencies"]:
        assert start_times[task["id"]] >= finish_times[dependency]

print("\nAll integrated HAPS tests passed!")
