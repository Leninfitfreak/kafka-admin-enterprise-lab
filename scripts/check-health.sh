#!/usr/bin/env bash
set -euo pipefail

docker compose ps
docker compose exec kafka1 kafka-topics --bootstrap-server kafka1:9092 --describe
curl -fsS http://localhost:8081/subjects >/dev/null && echo "schema-registry: ok"
curl -fsS http://localhost:8083/connectors >/dev/null && echo "kafka-connect: ok"
curl -fsS http://localhost:8088/info >/dev/null && echo "ksqldb: ok"
