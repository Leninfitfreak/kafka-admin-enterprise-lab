# Offset reset issue

## Symptoms
- Consumer replays old messages or skips expected data.

## Root cause
Offsets were reset incorrectly or the group was recreated unexpectedly.

## Commands
```bash
./scripts/check-consumer-lag.sh
docker compose exec kafka1 kafka-consumer-groups --bootstrap-server kafka1:9092 --group orders-service --describe
```

## Resolution
Stop consumers, reset offsets intentionally with a reviewed target, then restart and verify the position.
