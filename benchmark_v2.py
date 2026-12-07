import time
import random
import multiprocessing
from pymongo import MongoClient
import statistics
import csv

# MongoDB Connection (Pooling is enabled by default in PyMongo)
MONGO_URI = "mongodb://localhost:27017/?maxPoolSize=100"
DURATION = 60  # seconds per client level, as per project brief

# Campus weights must match generate_data.py's real distribution,
# or the workload mix doesn't reflect what's actually in the collection.
CAMPUSES = ["M", "L", "F"]
CAMPUS_WEIGHTS = [0.5, 0.3, 0.2]


def sample_sids_per_campus(sample_size=2000):
    """
    Pull real sids straight from the collection instead of guessing numeric
    ranges. Immune to any future change in how generate_data.py assigns sids.
    """
    client = MongoClient(MONGO_URI)
    col = client["riu_db"]["students"]
    sids = {}
    for campus in CAMPUSES:
        docs = col.aggregate([
            {"$match": {"campus": campus}},
            {"$sample": {"size": sample_size}},
            {"$project": {"sid": 1, "_id": 0}}
        ])
        sids[campus] = [d["sid"] for d in docs]
        if not sids[campus]:
            raise RuntimeError(f"No documents found for campus {campus} — "
                                f"did generate_data.py run successfully?")
    client.close()
    return sids


def worker_process(client_id, duration, sample_sids, result_queue):
    """Har client ek alag process mein chalega."""
    client = MongoClient(MONGO_URI)
    col = client["riu_db"]["students"]

    latencies = []
    ops = 0
    stop_time = time.time() + duration

    while time.time() < stop_time:
        start = time.time()

        campus = random.choices(CAMPUSES, weights=CAMPUS_WEIGHTS)[0]
        sid = random.choice(sample_sids[campus])  # a real, existing sid

        r = random.random()

        try:
            if r < 0.70:
                # 70% Read by key (Q2)
                col.find_one({"campus": campus, "sid": sid})
            elif r < 0.90:
                # 20% Insert enrollment
                col.update_one(
                    {"campus": campus, "sid": sid},
                    {"$push": {"enrollments": {
                        "cid": random.randint(1, 900),
                        "grade": random.choice(["A", "B", "C"]),
                        "semester": "Spring 2027"
                    }}}
                )
            else:
                # 10% Critical update (Q1)
                col.update_one(
                    {"campus": campus, "sid": sid, "cgpa": {"$lt": 2.0}},
                    {"$set": {"status": "Probation"}}
                )

            latency = (time.time() - start) * 1000
            latencies.append(latency)
            ops += 1
        except Exception:
            pass

    result_queue.put({
        "client_id": client_id,
        "ops": ops,
        "latencies": latencies
    })


def run_benchmark(num_clients, sample_sids):
    print(f"Running benchmark with {num_clients} clients for {DURATION} seconds...")

    result_queue = multiprocessing.Queue()
    processes = []

    start_time = time.time()

    for i in range(num_clients):
        p = multiprocessing.Process(
            target=worker_process,
            args=(i, DURATION, sample_sids, result_queue)
        )
        processes.append(p)
        p.start()

    for p in processes:
        p.join()

    total_time = time.time() - start_time

    all_latencies = []
    total_ops = 0
    for _ in range(num_clients):
        result = result_queue.get()
        all_latencies.extend(result["latencies"])
        total_ops += result["ops"]

    all_latencies.sort()

    throughput = total_ops / total_time
    avg_latency = statistics.mean(all_latencies) if all_latencies else 0
    p95_latency = all_latencies[int(len(all_latencies) * 0.95)] if all_latencies else 0

    return {
        "clients": num_clients,
        "throughput": round(throughput, 2),
        "avg_latency": round(avg_latency, 2),
        "p95_latency": round(p95_latency, 2),
        "total_ops": total_ops
    }


if __name__ == "__main__":
    print("=" * 75)
    print("RIU MongoDB Baseline Benchmark (60s per run, with Connection Pooling)")
    print("=" * 75)

    print("Sampling real sids per campus from the collection ...")
    sample_sids = sample_sids_per_campus()
    for c in CAMPUSES:
        print(f"   {c}: sampled {len(sample_sids[c])} real sids")

    print(f"{'Clients':<10} {'Throughput':<15} {'Avg Latency':<15} {'P95 Latency':<15} {'Total Ops':<15}")
    print("-" * 75)

    results = []
    for c in [1, 4, 8, 16]:
        r = run_benchmark(c, sample_sids)
        results.append(r)
        print(f"{r['clients']:<10} {r['throughput']:<15} {r['avg_latency']:<15} {r['p95_latency']:<15} {r['total_ops']:<15}")

    print("\n" + "=" * 75)
    print("Benchmark Complete!")
    print("=" * 75)

    with open("baseline_results_60s.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["clients", "throughput", "avg_latency", "p95_latency", "total_ops"])
        writer.writeheader()
        writer.writerows(results)

    print("Results saved to baseline_results_60s.csv")