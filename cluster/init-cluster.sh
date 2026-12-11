#!/bin/bash
set -e

DC="docker compose -f docker-compose.cluster.yml"

docker_eval() {
  $DC exec -T "$1" mongosh --quiet --eval "$2"
}

wait_for() {
  until docker_eval "$1" "db.adminCommand('ping')" > /dev/null 2>&1; do sleep 1; done
}

wait_primary() {
  until docker_eval "$1" "quit(rs.hello().isWritablePrimary ? 0 : 1)" > /dev/null 2>&1; do sleep 1; done
}

# 1. Start only config servers and shards (NO mongos yet)
$DC up -d config1 config2 config3 shard1a shard1b shard1c shard2a shard2b shard2c

# 2. Wait for them to be ready
for s in config1 shard1a shard2a; do wait_for "$s"; done

# 3. Initiate Replica Sets
docker_eval config1 'rs.initiate({_id: "cfgrs", configsvr: true, members: [
  {_id: 0, host: "config1:27017"}, {_id: 1, host: "config2:27017"}, {_id: 2, host: "config3:27017"}]})'

docker_eval shard1a 'rs.initiate({_id: "shard1rs", settings: {electionTimeoutMillis: 2000}, members: [
  {_id: 0, host: "shard1a:27017"}, {_id: 1, host: "shard1b:27017"}, {_id: 2, host: "shard1c:27017"}]})'

docker_eval shard2a 'rs.initiate({_id: "shard2rs", settings: {electionTimeoutMillis: 2000}, members: [
  {_id: 0, host: "shard2a:27017"}, {_id: 1, host: "shard2b:27017"}, {_id: 2, host: "shard2c:27017"}]})'

# 4. Wait for Primaries to be elected
for s in config1 shard1a shard2a; do wait_primary "$s"; done

# 5. NOW start mongos (It will connect to the ready config servers)
$DC up -d mongos
wait_for mongos

# 6. Add Shards, Enable Sharding, and Apply Zones
docker_eval mongos '
sh.addShard("shard1rs/shard1a:27017,shard1b:27017,shard1c:27017");
sh.addShard("shard2rs/shard2a:27017,shard2b:27017,shard2c:27017");
sh.enableSharding("riu_db");
sh.shardCollection("riu_db.students", {campus: 1, sid: 1});
sh.addShardToZone("shard1rs", "M");
sh.addShardToZone("shard2rs", "LF");
sh.updateZoneKeyRange("riu_db.students", {campus: "M", sid: MinKey()}, {campus: "M", sid: MaxKey()}, "M");
sh.updateZoneKeyRange("riu_db.students", {campus: "L", sid: MinKey()}, {campus: "L", sid: MaxKey()}, "LF");
sh.updateZoneKeyRange("riu_db.students", {campus: "F", sid: MinKey()}, {campus: "F", sid: MaxKey()}, "LF");
sh.status()'

echo "Cluster initialization complete!"