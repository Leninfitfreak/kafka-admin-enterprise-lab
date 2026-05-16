# Monitoring notes

The default stack uses Kafka Exporter for:

- broker count
- partition ISR state
- under-replicated partitions
- offsets
- consumer lag

That is enough for the core admin exercises in this repo.

For a production-grade dashboard, extend the stack with:

- JMX Exporter on each broker for JVM metrics, request latency, controller metrics, and broker internals
- node-level or container-level exporters for filesystem and disk usage
- alerts for lag growth, ISR shrinkage, offline partitions, restart loops, and disk pressure
