import sys
import time
import json
from pymongo import MongoClient
from pymongo.write_concern import WriteConcern

run_id = sys.argv[1]
w_mode = sys.argv[2]
duration = int(sys.argv[3])

# retryWrites=false is CRITICAL for testing partitions
client = MongoClient("mongodb://localhost:27017/?retryWrites=false")
db = client["riu_db"]

if w_mode == "majority":
    col = db.students.with_options(write_concern=WriteConcern(w="majority", wtimeout=2000))
else:
    col = db.students.with_options(write_concern=WriteConcern(w=1))

tried = 0
acked = 0
errors = 0

print(f"Writing with {w_mode} for {duration} seconds...")
stop_time = time.time() + duration

while time.time() < stop_time:
    tried += 1
    try:
        # Insert a NEW unique document for each attempt
        col.insert_one({
            "campus": "M",
            "sid": 9990000 + tried, # unique sid
            "name": f"T2_Test_{run_id}",
            "status": "Probation",
            "t2run": run_id
        })
        acked += 1
    except Exception as e:
        errors += 1
    time.sleep(0.2)

print(json.dumps({"run": run_id, "w": w_mode, "tried": tried, "acknowledged": acked, "errors": errors}))