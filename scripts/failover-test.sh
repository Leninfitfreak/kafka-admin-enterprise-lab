#!/usr/bin/env bash
set -euo pipefail

echo "Stopping kafka2 to simulate a broker outage..."
docker compose stop kafka2
sleep 15
docker compose exec kafka1 kafka-topics --bootstrap-server kafka1:9092 --describe
docker compose exec kafka1 kafka-consumer-groups --bootstrap-server kafka1:9092 --all-groups --describe || true
echo "Restarting kafka2..."
docker compose start kafka2
