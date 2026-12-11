#!/bin/bash
DC="docker compose -f docker-compose.cluster.yml"
mkdir -p results/logs
LOG="results/logs/t2_$(date +%Y%m%d_%H%M%S).log"
ISOLATE_AFTER=5
ISOLATE_FOR=20
DURATION=35  # 5s warmup + 20s partition + 10s post-recovery

run_case() {
  W=$1
  RUN="t2_w${W}_$(date +%s)"
  
  # Find the actual primary of Shard 1
  PRIMARY=""
  for m in shard1a shard1b shard1c; do
    is_master=$(docker exec "$m" mongosh --quiet --eval 'rs.isMaster().ismaster' 2>/dev/null || echo "false")
    if [ "$is_master" = "true" ]; then PRIMARY="$m"; break; fi
  done
  
  NET=$(docker inspect -f '{{range $k, $v := .NetworkSettings.Networks}}{{$k}}{{end}}' "$PRIMARY")

  echo "=== w=$W: isolating shard 1 PRIMARY ($PRIMARY) for ${ISOLATE_FOR}s ===" | tee -a "$LOG"

  python3 tests/t2_writer.py "$RUN" "$W" "$DURATION" > "/tmp/t2_$RUN.out" 2>&1 &
  WRITER=$!

  sleep $ISOLATE_AFTER
  echo "$(date +%H:%M:%S) disconnect $PRIMARY from $NET" | tee -a "$LOG"
  docker network disconnect "$NET" "$PRIMARY"
  
  sleep $ISOLATE_FOR
  docker network connect "$NET" "$PRIMARY"
  echo "$(date +%H:%M:%S) reconnected $PRIMARY" | tee -a "$LOG"

  wait $WRITER
  
  echo "Writer Output:" | tee -a "$LOG"
  cat "/tmp/t2_$RUN.out" | tee -a "$LOG"

  echo "Waiting 30 seconds for replication to catch up..." | tee -a "$LOG"
  sleep 30
  
  # Count via mongos
  SURVIVED=$(docker exec -i mongos mongosh --quiet riu_db --eval "db.students.countDocuments({t2run: '$RUN'})" | tr -d '\r')  
  echo "w=$W: documents that survived after reconnect = $SURVIVED" | tee -a "$LOG"
  echo | tee -a "$LOG"
}

run_case 1
run_case majority
echo "Log saved to $LOG"