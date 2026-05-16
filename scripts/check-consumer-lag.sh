#!/usr/bin/env bash
set -euo pipefail

docker compose exec kafka1 kafka-consumer-groups \
  --bootstrap-server kafka1:9092 \
  --all-groups \
  --describe
