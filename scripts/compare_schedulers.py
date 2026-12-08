
from app.scheduler.parallel import simulate_parallel_schedule
from app.scheduler.haps import run_haps


# Same pipeline for all three scheduling algorithms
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

WORKERS = 2

# 1. Sequential baseline
sequential_time = sum(task["duration"] for task in tasks)

# 2. Existing greedy parallel scheduler
parallel_result = simulate_parallel_schedule(
    tasks,
    workers=WORKERS,
)
parallel_time = parallel_result["makespan"]

# 3. HAPS scheduler
haps_result = run_haps(
    tasks,
    workers=WORKERS,
)
haps_time = haps_result["makespan"]


def calculate_metrics(baseline, execution_time):
    speedup = baseline / execution_time
    reduction = ((baseline - execution_time) / baseline) * 100

    return round(speedup, 2), round(reduction, 2)


results = [
    ("Sequential", sequential_time),
    ("Greedy Parallel", parallel_time),
    ("HAPS", haps_time),
]

print("\n========== PIPELINEIQ SCHEDULER BENCHMARK ==========")
print(f"Available workers: {WORKERS}")
print(f"Total tasks: {len(tasks)}")

print("\n{:<20} {:<15} {:<15} {:<15}".format(
    "Scheduler", "Makespan (s)", "Speedup", "Reduction (%)"
))

for name, execution_time in results:
    speedup, reduction = calculate_metrics(
        sequential_time,
        execution_time,
    )

    print("{:<20} {:<15} {:<15} {:<15}".format(
        name,
        execution_time,
        speedup,
        reduction,
    ))

print("\n========== HAPS COMPARISON ==========")

difference = parallel_time - haps_time

if difference > 0:
    print(f"HAPS is {difference:.2f} seconds faster than Greedy Parallel.")
elif difference < 0:
    print(f"HAPS is {abs(difference):.2f} seconds slower than Greedy Parallel.")
else:
    print("HAPS and Greedy Parallel have equal makespan.")

print("\nBenchmark completed.")
