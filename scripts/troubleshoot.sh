#!/usr/bin/env bash
set -euo pipefail

echo "=== Containers ==="
docker compose ps
echo "=== Topics ==="
docker compose exec kafka1 kafka-topics --bootstrap-server kafka1:9092 --describe
echo "=== Consumer groups ==="
docker compose exec kafka1 kafka-consumer-groups --bootstrap-server kafka1:9092 --all-groups --describe || true
