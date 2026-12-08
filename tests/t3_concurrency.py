import random
import threading
import time
from pymongo import MongoClient, WriteConcern

client = MongoClient("mongodb://localhost:27017", maxPoolSize=100)
col = client["riu_db"]["students"].with_options(write_concern=WriteConcern(w="majority"))

CAMPUS = "M"
SIDS = list(range(1, 501))
BATCH = 20


def reset():
    col.update_many({"campus": CAMPUS, "sid": {"$in": SIDS}}, {"$set": {"cgpa": 1.5, "status": "Active"}})


def critical_unsafe(sid, barrier):
    barrier.wait()
    doc = col.find_one({"campus": CAMPUS, "sid": sid})
    if doc["cgpa"] < 2.0:
        time.sleep(random.uniform(0, 0.01))
        col.update_one({"campus": CAMPUS, "sid": sid}, {"$set": {"status": "Probation"}})


def critical_safe(sid, barrier):
    barrier.wait()
    col.update_one({"campus": CAMPUS, "sid": sid, "cgpa": {"$lt": 2.0}}, {"$set": {"status": "Probation"}})


def correction(sid, barrier):
    barrier.wait()
    time.sleep(random.uniform(0, 0.01))
    col.update_one({"campus": CAMPUS, "sid": sid}, {"$set": {"cgpa": 3.5, "status": "Active"}})


def run(label, critical):
    reset()
    for i in range(0, len(SIDS), BATCH):
        threads = []
        for sid in SIDS[i:i + BATCH]:
            barrier = threading.Barrier(2)
            threads.append(threading.Thread(target=critical, args=(sid, barrier)))
            threads.append(threading.Thread(target=correction, args=(sid, barrier)))
        for t in threads:
            t.start()
        for t in threads:
            t.join()
    broken = col.count_documents({"campus": CAMPUS, "sid": {"$in": SIDS}, "status": "Probation", "cgpa": {"$gte": 2.0}})
    print(f"{label}: {len(SIDS)} students, rule broken (Probation with CGPA >= 2.0) = {broken}")


print("Rule: a student on Probation must have CGPA < 2.0")
run("Without safeguard (read, then write)", critical_unsafe)
run("With safeguard (one conditional atomic update, w=majority)", critical_safe)
