# Under replicated partitions

## Symptoms
- Grafana panel is above zero.
- Topic descriptions show ISR smaller than replica set.

## Root cause
A follower broker is unavailable or cannot keep up.

## Commands
```bash
docker compose exec kafka1 kafka-topics --bootstrap-server kafka1:9092 --describe
docker compose ps
```

## Resolution
Recover the broker, validate network and disk health, then confirm ISR returns to the full replica set.
