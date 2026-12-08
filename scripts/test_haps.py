
from app.scheduler.haps import run_haps


tasks = [
    {"id": "checkout", "duration": 10, "dependencies": []},
    {"id": "backend_build", "duration": 30, "dependencies": ["checkout"]},
    {"id": "frontend_build", "duration": 20, "dependencies": ["checkout"]},
    {"id": "backend_tests", "duration": 25, "dependencies": ["backend_build"]},
    {"id": "frontend_tests", "duration": 15, "dependencies": ["frontend_build"]},
    {
        "id": "integration_tests",
        "duration": 20,
        "dependencies": ["backend_tests", "frontend_tests"],
    },
]

result = run_haps(tasks, workers=2)

print("\n--- HAPS Scheduling Result ---")
print("Algorithm:", result["algorithm"])
print("Workers:", result["workers"])
print("Tasks completed:", result["tasks_completed"])
print("Makespan:", result["makespan"])
print("Critical path:", result["critical_path"])

print("\n--- Worker Assignments ---")

for item in result["schedule"]:
    print(item)

assert result["tasks_completed"] == len(tasks)
assert result["makespan"] > 0

print("\nHAPS tests passed!")
