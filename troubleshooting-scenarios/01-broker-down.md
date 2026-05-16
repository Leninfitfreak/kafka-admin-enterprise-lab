# Broker down

## Symptoms
- `docker compose ps` shows one broker stopped.
- `kafka-topics --describe` shows fewer in-sync replicas.
- Grafana shows broker count drop.

## Root cause
Broker process or host is unavailable.

## Commands
```bash
docker compose ps
docker compose logs kafka2
docker compose exec kafka1 kafka-topics --bootstrap-server kafka1:9092 --describe
```

## Resolution
Restart the broker, confirm ISR recovery, and verify producers remain healthy because topics use replication factor 3 with `min.insync.replicas=2`.
