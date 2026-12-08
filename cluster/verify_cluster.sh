#!/bin/bash
DC="docker compose -f docker-compose.cluster.yml"

echo "Shard distribution"
$DC exec -T mongos mongosh --quiet --eval 'db.getSiblingDB("riu_db").students.getShardDistribution()'

for shard in 1 2; do
  echo
  echo "Document count on each member of shard $shard"
  for m in a b c; do
    n=$($DC exec -T "shard$shard$m" mongosh --quiet --eval 'db.getMongo().setReadPref("secondaryPreferred"); print(db.getSiblingDB("riu_db").students.countDocuments({}))' | tr -d '\r')
    echo "shard$shard$m: $n"
  done
done
