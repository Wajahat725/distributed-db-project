#!/bin/bash
SHARD=${1:-1}
DC="docker compose -f docker-compose.cluster.yml"
mkdir -p results/logs
LOG="results/logs/t1_shard${SHARD}_$(date +%Y%m%d_%H%M%S).log"

CAMPUS=M
[ "$SHARD" = "2" ] && CAMPUS=L

PRIMARY=$(bash cluster/find_primary.sh "$SHARD")
echo "Shard $SHARD primary: $PRIMARY" | tee -a "$LOG"

python tests/t1_writer.py "$CAMPUS" 45 >> "$LOG" 2>&1 &
WRITER=$!

sleep 10
echo "$(date +%H:%M:%S.%N | cut -c1-12) killing $PRIMARY" | tee -a "$LOG"
$DC kill "$PRIMARY"

wait $WRITER
$DC start "$PRIMARY"
echo "Log saved to $LOG"
cat "$LOG"
