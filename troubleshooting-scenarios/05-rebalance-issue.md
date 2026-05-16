# Rebalance issue

## Symptoms
- Consumers repeatedly leave and rejoin groups.
- Processing pauses during frequent rebalances.

## Root cause
Consumers exceed poll interval, crash, or churn due to unstable deployments.

## Commands
```bash
docker compose logs consumer-app
docker compose exec kafka1 kafka-consumer-groups --bootstrap-server kafka1:9092 --describe --group orders-service
```

## Resolution
Reduce processing time, tune consumer settings carefully, and keep deployments coordinated.
