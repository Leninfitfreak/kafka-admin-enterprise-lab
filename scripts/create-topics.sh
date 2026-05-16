#!/usr/bin/env bash
set -euo pipefail

BOOTSTRAP_SERVERS="${BOOTSTRAP_SERVERS:-kafka1:9092}"

echo "Waiting for Kafka..."
until kafka-topics --bootstrap-server "${BOOTSTRAP_SERVERS}" --list >/dev/null 2>&1; do
  sleep 3
done

create_topic() {
  local topic="$1"
  local partitions="$2"
  local retention_ms="$3"
  kafka-topics \
    --bootstrap-server "${BOOTSTRAP_SERVERS}" \
    --create \
    --if-not-exists \
    --topic "${topic}" \
    --partitions "${partitions}" \
    --replication-factor 3 \
    --config min.insync.replicas=2 \
    --config retention.ms="${retention_ms}"
}

create_topic "orders" 3 604800000
create_topic "payments" 3 604800000
create_topic "notifications" 3 604800000
create_topic "dead-letter-queue" 3 1209600000

echo "Topics ready:"
kafka-topics --bootstrap-server "${BOOTSTRAP_SERVERS}" --describe
