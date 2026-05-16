# Disk full issue

## Symptoms
- Broker logs show disk write errors.
- Partitions become under-replicated.

## Root cause
Kafka data directories ran out of free space.

## Commands
```bash
docker compose exec kafka1 df -h
docker compose exec kafka1 du -sh /var/lib/kafka/data
docker compose exec kafka1 kafka-log-dirs --bootstrap-server kafka1:9092 --describe
```

## Resolution
Increase capacity, reduce retention where justified, and confirm topic retention policies match business needs.
