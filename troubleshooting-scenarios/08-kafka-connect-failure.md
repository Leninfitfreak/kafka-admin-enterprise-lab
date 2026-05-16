# Kafka Connect failure

## Symptoms
- Connector state is `FAILED`.
- Tasks stop moving records.

## Root cause
Bad connector config, missing file path, or converter mismatch.

## Commands
```bash
curl http://localhost:8083/connectors
curl http://localhost:8083/connectors/orders-file-source/status
docker compose logs kafka-connect
```

## Resolution
Fix config, validate task status, and restart the connector only after the root issue is corrected.
