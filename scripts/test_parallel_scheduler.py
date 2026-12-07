
from app.scheduler.parallel import simulate_parallel_schedule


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


print("\n========== PIPELINEIQ PARALLEL EXPERIMENT ==========")

results = []

for worker_count in [1, 2, 4]:

    result = simulate_parallel_schedule(
        tasks,
        workers=worker_count
    )

    results.append(result)

    print(f"\n--- WORKERS: {worker_count} ---")

    for record in result["schedule"]:
        print(
            f"{record['task_id']:<20} "
            f"Worker {record['worker']} | "
            f"Start: {record['start_time']:>5.1f}s | "
            f"Finish: {record['finish_time']:>5.1f}s"
        )

    print(f"Makespan: {result['makespan']:.1f} seconds")
    print(f"Tasks completed: {result['tasks_completed']}")


sequential_time = results[0]["makespan"]

print("\n========== PERFORMANCE COMPARISON ==========")

for result in results:

    speedup = sequential_time / result["makespan"]

    improvement = (
        (sequential_time - result["makespan"])
        / sequential_time
    ) * 100

    print(
        f"{result['workers']} workers | "
        f"Time: {result['makespan']:.1f}s | "
        f"Speedup: {speedup:.2f}x | "
        f"Time reduction: {improvement:.2f}%"
    )

print("\n================================================")
