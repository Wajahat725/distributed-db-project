#!/bin/bash
DC="docker compose -f docker-compose.cluster.yml"
mkdir -p results/logs
LOG="results/logs/t2_$(date +%Y%m%d_%H%M%S).log"
DUR=45
ISOLATE_AFTER=6
ISOLATE_FOR=35

run_case() {
  W=$1
  SKIP=$2
  RUN="t2_w${W}_$(date +%s)"
  PRIMARY=$(bash cluster/find_primary.sh 1)
  NET=$(docker inspect -f '{{range $k, $v := .NetworkSettings.Networks}}{{$k}}{{end}}' "$PRIMARY")

  echo "=== w=$W: isolating shard 1 primary $PRIMARY for ${ISOLATE_FOR}s ===" | tee -a "$LOG"

  { echo "const RUN='$RUN', WC='$W', SKIP=$SKIP, DUR=$DUR;"; cat tests/t2_writer.js; } \
    | docker exec -i "$PRIMARY" mongosh --quiet > "/tmp/t2_$RUN.out" &
  WRITER=$!

  sleep $ISOLATE_AFTER
  echo "$(date +%H:%M:%S) disconnect $PRIMARY from $NET" | tee -a "$LOG"
  docker network disconnect "$NET" "$PRIMARY"
  sleep $ISOLATE_FOR
  docker network connect "$NET" "$PRIMARY"
  echo "$(date +%H:%M:%S) reconnected $PRIMARY" | tee -a "$LOG"

  wait $WRITER
  cat "/tmp/t2_$RUN.out" | tee -a "$LOG"

  sleep 25
  SURVIVED=$($DC exec -T mongos mongosh --quiet --eval "print(db.getSiblingDB('riu_db').students.countDocuments({t2run: '$RUN'}))" | tr -d '\r')
  echo "w=$W: documents that survived after reconnect = $SURVIVED" | tee -a "$LOG"
  echo | tee -a "$LOG"
}

run_case 1 0
run_case majority 20000
echo "Log saved to $LOG"
