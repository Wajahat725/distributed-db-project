from pymongo import MongoClient
import random

client = MongoClient("mongodb://localhost:27017")
db = client["riu_db"]
col = db["students"]

col.delete_many({})

programs = ["CS", "SE", "EE"]
statuses = ["Active", "Graduated", "Suspended"]
campuses = ["M", "L", "F"]
campus_weights = [0.5, 0.3, 0.2]

counters = {"M": 0, "L": 0, "F": 0}
offsets = {"M": 0, "L": 100000, "F": 200000}

docs = []
total = 200000

for i in range(1, total + 1):
    campus = random.choices(campuses, weights=campus_weights)[0]

    counters[campus] += 1
    sid = offsets[campus] + counters[campus]

    enrollments = []
    for _ in range(random.randint(1, 5)):
        enrollments.append({
            "cid": random.randint(1, 900),
            "grade": random.choice(["A", "B", "C", "D", "F"]),
            "semester": "Fall 2026"
        })

    doc = {
        "sid": sid,
        "name": f"Student_{campus}_{sid}",
        "campus": campus,
        "program": random.choice(programs),
        "cgpa": round(random.uniform(1.0, 4.0), 2),
        "status": random.choice(statuses),
        "enrollments": enrollments
    }
    docs.append(doc)

    if len(docs) == 5000:
        col.insert_many(docs)
        docs = []
        print(f"Inserted {i} documents...")

if docs:
    col.insert_many(docs)

# Must exist before benchmarking, or every query is a full collection scan.
col.create_index([("campus", 1), ("sid", 1)])
print("\nCreated index on (campus, sid)")

print(f"\nTotal documents inserted: {col.count_documents({})}")
print("Campus distribution and real sid ranges:")
for c in campuses:
    count = col.count_documents({"campus": c})
    min_sid = offsets[c] + 1 if count > 0 else None
    max_sid = offsets[c] + counters[c] if count > 0 else None
    print(f"   {c}: {count} documents, sid range {min_sid}-{max_sid}")