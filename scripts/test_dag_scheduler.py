
from app.scheduler.dag import analyze_dag


tasks = [
    {
        "id": "checkout",
        "duration": 10,
        "dependencies": []
    },
    {
        "id": "backend_build",
        "duration": 30,
        "dependencies": ["checkout"]
    },
    {
        "id": "frontend_build",
        "duration": 20,
        "dependencies": ["checkout"]
    },
    {
        "id": "backend_tests",
        "duration": 25,
        "dependencies": ["backend_build"]
    },
    {
        "id": "frontend_tests",
        "duration": 15,
        "dependencies": ["frontend_build"]
    },
    {
        "id": "integration_tests",
        "duration": 20,
        "dependencies": [
            "backend_tests",
            "frontend_tests"
        ]
    }
]


result = analyze_dag(tasks)

print("\n========== PIPELINEIQ DAG ANALYSIS ==========")

print("\nTopological execution order:")
for task in result["topological_order"]:
    print(f"  -> {task}")

print("\nTasks ready at the beginning:")
print(result["ready_tasks"])

print("\nTask timing:")
for task in result["topological_order"]:
    print(
        f"{task}: "
        f"Start={result['earliest_start'][task]}s, "
        f"Finish={result['earliest_finish'][task]}s"
    )

print("\nCritical path:")
print(" -> ".join(result["critical_path"]))

print(
    "\nEstimated pipeline duration:",
    result["critical_path_duration"],
    "seconds"
)

print("\n=============================================")
