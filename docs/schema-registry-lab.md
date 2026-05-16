# Schema Registry lab

Register v1:

```bash
curl -X POST http://localhost:8081/subjects/orders-value/versions \
  -H "Content-Type: application/vnd.schemaregistry.v1+json" \
  --data "{\"schema\":$(python -c \"import json; print(json.dumps(open('schemas/order-created-v1.avsc').read()))\")}"
```

Set compatibility:

```bash
curl -X PUT http://localhost:8081/config/orders-value \
  -H "Content-Type: application/vnd.schemaregistry.v1+json" \
  --data '{"compatibility":"BACKWARD"}'
```

Try v2:

```bash
curl -X POST http://localhost:8081/compatibility/subjects/orders-value/versions/latest \
  -H "Content-Type: application/vnd.schemaregistry.v1+json" \
  --data "{\"schema\":$(python -c \"import json; print(json.dumps(open('schemas/order-created-v2-compatible.avsc').read()))\")}"
```

Try v3:

```bash
curl -X POST http://localhost:8081/compatibility/subjects/orders-value/versions/latest \
  -H "Content-Type: application/vnd.schemaregistry.v1+json" \
  --data "{\"schema\":$(python -c \"import json; print(json.dumps(open('schemas/order-created-v3-incompatible.avsc').read()))\")}"
```

The v2 schema adds a field with a default and is suitable for backward compatibility practice. The v3 schema changes `amount` from `double` to `string`, which is intentionally unsafe.
