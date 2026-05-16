# Schema compatibility issue

## Symptoms
- Schema registration fails.
- Producers cannot roll out a new format safely.

## Root cause
The new schema violates the configured compatibility mode.

## Commands
```bash
curl http://localhost:8081/config/orders-value
curl http://localhost:8081/subjects/orders-value/versions
```

## Resolution
Add defaults for new fields, avoid unsafe type changes, and test compatibility before deployment.
