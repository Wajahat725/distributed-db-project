#!/bin/bash
DC="docker compose -f docker-compose.cluster.yml"
mkdir -p results/logs
LOG="results/logs/t4_mongos_$(date +%Y%m%d_%H%M%S).log"

{
  echo "Before: query through mongos"
  python -c "from pymongo import MongoClient; print(MongoClient('mongodb://localhost:27017', serverSelectionTimeoutMS=3000)['riu_db']['students'].count_documents({'campus': 'M'}))"

  echo "Killing mongos (the only router)"
  $DC kill mongos

  echo "During outage: same query"
  python -c "from pymongo import MongoClient; print(MongoClient('mongodb://localhost:27017', serverSelectionTimeoutMS=3000)['riu_db']['students'].count_documents({'campus': 'M'}))" 2>&1 | tail -1

  echo "Restarting mongos"
  $DC start mongos
  sleep 10
  python -c "from pymongo import MongoClient; print(MongoClient('mongodb://localhost:27017', serverSelectionTimeoutMS=5000)['riu_db']['students'].count_documents({'campus': 'M'}))"
} 2>&1 | tee "$LOG"
