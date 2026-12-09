#!/bin/bash
DC="docker compose -f docker-compose.cluster.yml"

primary_of() {
  for m in a b c; do
    p=$($DC exec -T "shard$1$m" mongosh --quiet --eval 'print(rs.hello().primary)' 2>/dev/null | tr -d '\r\n ')
    if [ -n "$p" ] && [ "$p" != "undefined" ]; then
      echo "${p%%:*}"
      return
    fi
  done
}

if [ -n "$1" ]; then
  primary_of "$1"
else
  echo "shard1 primary: $(primary_of 1)"
  echo "shard2 primary: $(primary_of 2)"
fi
