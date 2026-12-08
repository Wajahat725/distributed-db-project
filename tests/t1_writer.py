import json
import sys
import time
from datetime import datetime
from pymongo import MongoClient, WriteConcern

campus = sys.argv[1]
duration = int(sys.argv[2])


def ts():
    return datetime.now().strftime("%H:%M:%S.%f")[:-3]


client = MongoClient("mongodb://localhost:27017", serverSelectionTimeoutMS=30000)
students = client["riu_db"]["students"]
col = students.with_options(write_concern=WriteConcern(w="majority"))

students.delete_many({"t1run": {"$exists": True}})
run = str(int(time.time()))

acked, ack_times, errors = [], [], 0
seq = 0
end = time.time() + duration
print(f"{ts()} writer started: campus={campus}, duration={duration}s, w=majority", flush=True)

while time.time() < end:
    seq += 1
    try:
        col.insert_one({"sid": 9000000 + seq, "campus": campus, "name": "T1_test", "cgpa": 3.0,
                        "status": "Active", "enrollments": [], "t1run": run, "t1seq": seq})
        acked.append(seq)
        ack_times.append(time.time())
    except Exception as e:
        errors += 1
        print(f"{ts()} ERROR seq={seq} {type(e).__name__}", flush=True)
        time.sleep(0.2)

stored = {d["t1seq"] for d in students.find({"t1run": run}, {"t1seq": 1})}
lost = [s for s in acked if s not in stored]

longest, at = 0, 0
for i in range(1, len(ack_times)):
    gap = ack_times[i] - ack_times[i - 1]
    if gap > longest:
        longest, at = gap, ack_times[i - 1]

print(f"{ts()} writer finished", flush=True)
print(json.dumps({
    "attempted": seq,
    "acknowledged": len(acked),
    "errors": errors,
    "stored": len(stored),
    "acknowledged_but_lost": len(lost),
    "longest_pause_seconds": round(longest, 2),
    "pause_started_at": datetime.fromtimestamp(at).strftime("%H:%M:%S.%f")[:-3] if at else None,
}, indent=2))
