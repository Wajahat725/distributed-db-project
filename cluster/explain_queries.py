from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017")
db = client["riu_db"]

queries = {
    "Read by key (campus + sid)": {"campus": "L", "sid": 150001},
    "Q1: one campus, CGPA < 2.0": {"campus": "M", "cgpa": {"$lt": 2.0}},
    "All campuses, CGPA < 2.0 (no campus)": {"cgpa": {"$lt": 2.0}},
}

for title, query in queries.items():
    plan = db.command("explain", {"find": "students", "filter": query}, verbosity="queryPlanner")
    winning = plan["queryPlanner"]["winningPlan"]
    shards = [s["shardName"] for s in winning.get("shards", [])]
    kind = "targeted" if len(shards) == 1 else "scatter-gather"
    print(f"{title}")
    print(f"   filter : {query}")
    print(f"   stage  : {winning['stage']}")
    print(f"   shards : {shards} ({kind})")
