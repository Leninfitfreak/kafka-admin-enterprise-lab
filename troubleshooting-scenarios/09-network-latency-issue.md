# Network latency issue

## Symptoms
- Producer retries increase.
- Consumer fetches slow down.
- Request latency climbs in a full JMX-backed monitoring stack.

## Root cause
Packet loss, DNS problems, or overloaded network paths.

## Commands
```bash
docker compose exec kafka1 ping -c 3 kafka2
docker compose exec kafka1 kafka-broker-api-versions --bootstrap-server kafka2:9092
docker compose logs kafka1
```

## Resolution
Check DNS, container networking, and host pressure; then re-test broker-to-broker connectivity.
