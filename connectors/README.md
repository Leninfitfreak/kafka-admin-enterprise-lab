# Kafka Connect examples

Register the file source connector:

```bash
curl -X POST http://localhost:8083/connectors \
  -H "Content-Type: application/json" \
  --data @connectors/file-source.json
```

Register the file sink connector:

```bash
curl -X POST http://localhost:8083/connectors \
  -H "Content-Type: application/json" \
  --data @connectors/file-sink.json
```

Inspect connectors:

```bash
curl http://localhost:8083/connectors
curl http://localhost:8083/connectors/orders-file-source/status
curl http://localhost:8083/connectors/notifications-file-sink/status
```

The built-in `FileStreamSource` and `FileStreamSink` connectors are intentionally simple. They are useful for practicing REST operations and task troubleshooting, not for production ingestion.
