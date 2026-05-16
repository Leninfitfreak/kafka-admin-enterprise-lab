#!/usr/bin/env bash
set -euo pipefail

GROUP="${1:-orders-service}"
TOPIC="${2:-orders}"

docker compose stop consumer-app payment-consumer notification-consumer
docker compose exec kafka1 kafka-consumer-groups \
  --bootstrap-server kafka1:9092 \
  --group "${GROUP}" \
  --topic "${TOPIC}" \
  --reset-offsets \
  --to-earliest \
  --execute
docker compose start consumer-app payment-consumer notification-consumer
