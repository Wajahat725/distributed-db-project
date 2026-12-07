import time
import random
import threading
from pymongo import MongoClient
import statistics

MONGO_URI = "mongodb://localhost:27017"

def run_benchmark(num_clients, duration=60):
    client = MongoClient(MONGO_URI)
    col = client["riu_db"]["students"]
    
    latencies = []
    ops = 0
    stop_time = time.time() + duration
    
    def worker():
        nonlocal ops
        while time.time() < stop_time:
            start = time.time()
            campus = random.choice(["M", "L", "F"])
            sid = random.randint(1, 200000)
            
            r = random.random()
            if r < 0.70:
                # 70% read by key
                col.find_one({"campus": campus, "sid": sid})
            elif r < 0.90:
                # 20% insert enrollment
                col.update_one(
                    {"campus": campus, "sid": sid},
                    {"$push": {"enrollments": {"cid": random.randint(1, 900), "grade": "A", "semester": "Spring 2027"}}}
                )
            else:
                # 10% critical update
                col.update_one(
                    {"campus": campus, "sid": sid, "cgpa": {"$lt": 2.0}, "status": "Active"},
                    {"$set": {"status": "Probation"}}
                )
            
            latencies.append((time.time() - start) * 1000)
            ops += 1
    
    threads = [threading.Thread(target=worker) for _ in range(num_clients)]
    for t in threads: t.start()
    for t in threads: t.join()
    
    latencies.sort()
    return {
        "clients": num_clients,
        "throughput": round(ops / duration, 2),
        "avg_latency": round(statistics.mean(latencies), 2),
        "p95_latency": round(latencies[int(len(latencies) * 0.95)], 2)
    }

# Run benchmark for 1, 4, 8, 16 clients
print(f"{'Clients':<10} {'Throughput':<15} {'Avg Latency':<15} {'P95 Latency':<15}")
print("-" * 55)
for c in [1, 4, 8, 16]:
    result = run_benchmark(c, duration=30)  # 30 sec for quick test, can change to 60
    print(f"{result['clients']:<10} {result['throughput']:<15} {result['avg_latency']:<15} {result['p95_latency']:<15}")