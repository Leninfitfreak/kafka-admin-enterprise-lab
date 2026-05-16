# Consumer lag

## Symptoms
- Lag rises in Grafana.
- `kafka-consumer-groups` shows growing `LAG`.

## Root cause
Consumer throughput is lower than producer throughput, or a consumer is unhealthy.

## Commands
```bash
./scripts/check-consumer-lag.sh
docker compose logs consumer-app
```

## Resolution
Check errors first, then scale consumers, increase partitions when appropriate, or reduce per-message processing time.
