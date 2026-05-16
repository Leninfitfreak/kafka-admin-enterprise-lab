# kafka-admin-enterprise-lab

Enterprise-style Kafka administration practice project for local interview preparation. The lab combines a three-broker Confluent Platform cluster, monitoring, Kafka UI, Schema Registry, Kafka Connect, ksqlDB, REST Proxy, and Python microservices that simulate an e-commerce workflow.

## Architecture

```text
                         +----------------------+
                         |      producer-app    |
                         |  order_created JSON  |
                         +----------+-----------+
                                    |
                                    v
        +------------------------------------------------------+
        |                Kafka cluster                         |
        |  kafka1 + kafka2 + kafka3, RF=3, min ISR=2          |
        |  orders -> payments -> notifications                 |
        |                         dead-letter-queue            |
        +-----------+----------------------+-------------------+
                    |                      |
          +---------v--------+   +---------v-------------+
          | consumer-app     |   | payment-consumer      |
          | orders-service   |   | payment-service       |
          +---------+--------+   +---------+-------------+
                    |                      |
                    +----------+-----------+
                               |
                     +---------v--------------+
                     | notification-consumer  |
                     | notification-service   |
                     +------------------------+

Supporting services:
Schema Registry | Kafka Connect | ksqlDB | REST Proxy | Kafka UI
Prometheus <- Kafka Exporter -> Grafana
```

## Folder structure

```text
kafka-admin-enterprise-lab/
|-- docker-compose.yml
|-- producer/
|-- consumers/
|-- monitoring/
|-- grafana/
|-- prometheus/
|-- scripts/
|-- schemas/
|-- connectors/
|-- ksqldb/
|-- troubleshooting-scenarios/
|-- docs/
`-- README.md
```

## What this lab demonstrates

- Multi-broker Kafka administration
- Replication factor 3 and `min.insync.replicas=2`
- Disabled topic auto-creation
- Explicit topic retention and partitioning
- Consumer groups, lag, commits, and rebalance behavior
- Broker failover and ISR recovery
- DLQ routing and retry behavior
- Schema Registry evolution examples
- Kafka Connect REST operations
- ksqlDB stream and aggregation examples
- Monitoring and troubleshooting workflows

## Setup

Prerequisites:

- Docker Desktop or Docker Engine with Docker Compose v2
- Git Bash, WSL, or another shell that can run `.sh` scripts
- About 8 GB RAM available for the full stack

Start:

```bash
cd kafka-admin-enterprise-lab
chmod +x scripts/*.sh
./scripts/start.sh
```

Check health:

```bash
./scripts/check-health.sh
docker compose logs -f producer-app consumer-app payment-consumer notification-consumer
```

Stop:

```bash
./scripts/stop.sh
```

## Local URLs

| Service | URL | Notes |
|---|---|---|
| Kafka UI | http://localhost:8080 | Topics, partitions, groups, messages |
| Schema Registry | http://localhost:8081 | REST API |
| REST Proxy | http://localhost:8082 | Kafka over HTTP |
| Kafka Connect | http://localhost:8083 | Connector REST API |
| ksqlDB | http://localhost:8088 | Query endpoint |
| Prometheus | http://localhost:9090 | Metrics |
| Grafana | http://localhost:3000 | `admin` / `admin` |
| Kafka Exporter | http://localhost:9308/metrics | Prometheus metrics |

External broker access from the host:

- `localhost:19092`
- `localhost:29092`
- `localhost:39092`

Internal Docker clients use:

- `kafka1:9092`
- `kafka2:9092`
- `kafka3:9092`

## Topics

| Topic | Partitions | RF | Retention |
|---|---:|---:|---|
| `orders` | 3 | 3 | 7 days |
| `payments` | 3 | 3 | 7 days |
| `notifications` | 3 | 3 | 7 days |
| `dead-letter-queue` | 3 | 3 | 14 days |

Topics are created automatically by `topic-init` using [scripts/create-topics.sh](./scripts/create-topics.sh).

## Kafka concepts

- **Partition**: ordered log shard that allows parallelism.
- **Replication factor**: number of copies maintained for each partition.
- **Leader**: replica serving reads and writes for a partition.
- **ISR**: in-sync replicas that are caught up enough to be eligible for safe leadership.
- **Consumer group**: cooperating consumers that divide partitions among members.
- **Lag**: difference between latest topic offset and committed group offset.
- **Rebalance**: reassignment of partitions when group membership or subscriptions change.

## Message flow

1. `producer-app` writes `order_created` events to `orders`.
2. `consumer-app` validates the order and writes `payment_requested` to `payments`.
3. `payment-consumer` simulates payment processing and writes `payment_completed` to `notifications`.
4. `notification-consumer` logs the final delivery action.
5. Failed processing attempts are retried and then routed to `dead-letter-queue`.

## Core admin commands

Describe topics:

```bash
docker compose exec kafka1 kafka-topics --bootstrap-server kafka1:9092 --describe
```

List consumer groups:

```bash
docker compose exec kafka1 kafka-consumer-groups --bootstrap-server kafka1:9092 --list
```

Inspect lag:

```bash
./scripts/check-consumer-lag.sh
```

Browse DLQ:

```bash
docker compose exec kafka1 kafka-console-consumer \
  --bootstrap-server kafka1:9092 \
  --topic dead-letter-queue \
  --from-beginning
```

## Failover testing

```bash
./scripts/failover-test.sh
```

What to observe:

- Broker count decreases during the outage.
- ISR shrinks temporarily.
- Producers continue because RF=3 and `min.insync.replicas=2`.
- ISR recovers after the broker restarts.

## Consumer group testing

Scale the orders consumer:

```bash
docker compose up -d --scale consumer-app=2
./scripts/check-consumer-lag.sh
```

Watch partition ownership move between group members, then scale back:

```bash
docker compose up -d --scale consumer-app=1
```

## Offset testing

Reset a group to the earliest offset:

```bash
./scripts/reset-offsets.sh orders-service orders
```

This is intentionally operationally sensitive. Stop consumers first, confirm the target, execute, then verify the new committed position.

## Replication testing

```bash
docker compose stop kafka2
docker compose exec kafka1 kafka-topics --bootstrap-server kafka1:9092 --describe
docker compose start kafka2
```

Look for replica lists, leaders, ISR membership, and recovery.

## Monitoring

Grafana dashboard:

- Broker health
- Consumer lag
- Topic throughput
- Under-replicated partitions
- ISR count

See [docs/monitoring-notes.md](./docs/monitoring-notes.md) for the production extension path for JVM metrics, request latency, and disk telemetry.

## Schema Registry

Schema files:

- [schemas/order-created-v1.avsc](./schemas/order-created-v1.avsc)
- [schemas/order-created-v2-compatible.avsc](./schemas/order-created-v2-compatible.avsc)
- [schemas/order-created-v3-incompatible.avsc](./schemas/order-created-v3-incompatible.avsc)

Practice workflow:

```bash
cat docs/schema-registry-lab.md
```

Key interview point:

- Compatible evolution often means adding optional/defaulted fields.
- Unsafe changes include incompatible type changes or removing fields consumers still require.

## Kafka Connect

Examples:

- [connectors/file-source.json](./connectors/file-source.json)
- [connectors/file-sink.json](./connectors/file-sink.json)

```bash
curl -X POST http://localhost:8083/connectors \
  -H "Content-Type: application/json" \
  --data @connectors/file-source.json
```

## ksqlDB

Run the prepared examples:

```bash
docker compose exec -T ksqldb-server ksql http://ksqldb-server:8088 < ksqldb/queries.sql
```

Includes:

- stream creation
- materialized table
- hourly aggregation
- real-time query

## REST Proxy

Example produce request:

```bash
curl -X POST http://localhost:8082/topics/orders \
  -H "Content-Type: application/vnd.kafka.json.v2+json" \
  -H "Accept: application/vnd.kafka.v2+json" \
  --data '{"records":[{"value":{"event_id":"manual-1","event_type":"order_created","order_id":"ORD-100001","customer_id":"CUST-9001","amount":42.5,"currency":"USD","created_at":"2026-05-16T00:00:00Z"}}]}'
```

## Common troubleshooting commands

```bash
./scripts/troubleshoot.sh
docker compose logs kafka1
docker compose logs kafka-connect
docker compose exec kafka1 kafka-topics --bootstrap-server kafka1:9092 --describe
docker compose exec kafka1 kafka-consumer-groups --bootstrap-server kafka1:9092 --all-groups --describe
```

Scenario guides live in [troubleshooting-scenarios](./troubleshooting-scenarios).

## Interview preparation

Practice questions:

1. Why does replication factor 3 usually pair with `min.insync.replicas=2`?
2. What happens when an ISR shrinks below the minimum required for `acks=all`?
3. How do you distinguish producer backlog from consumer lag?
4. Why can a healthy consumer still rebalance too often?
5. How would you troubleshoot under-replicated partitions?
6. When is an offset reset appropriate, and what is the blast radius?
7. What metrics would you alert on for a production Kafka cluster?
8. How do Schema Registry compatibility modes reduce deployment risk?
9. What changes when you scale consumers beyond the partition count?
10. Why are advertised listeners critical in Docker and cloud networking?

Scenario drills:

- Broker down: confirm leadership and ISR behavior.
- Lag spike: determine whether the bottleneck is input, processing, or commits.
- Schema rollout: test a safe v2 and an unsafe v3.
- Connector failure: inspect REST status and task errors.
- Rebalance loop: inspect logs and group state.

Real production examples:

- E-commerce orders fan out into payments, fraud, fulfillment, and notification services.
- A payment outage should not erase orders; it should isolate failures with retries and DLQ routing.
- Capacity incidents often surface first as lag growth, ISR shrinkage, or disk pressure.

## Kafka admin learning roadmap

1. Core internals: brokers, partitions, replication, leaders, ISR
2. Client behavior: producers, consumers, commits, groups, rebalances
3. Operations: retention, compaction, quotas, storage, rolling restarts
4. Observability: lag, ISR, under-replicated partitions, request latency, disk
5. Ecosystem: Schema Registry, Connect, ksqlDB, REST Proxy
6. Security: TLS, SASL, ACLs
7. Reliability: capacity planning, disaster recovery, runbooks

## Real-world operational tips

- Prefer explicit topic creation over accidental auto-creation.
- Keep retention policy tied to business and recovery needs, not defaults.
- Treat lag as a symptom, not a root cause.
- Validate schema compatibility before rollout.
- Test failover while the system is healthy, not during the first outage.
- Separate dashboards for cluster health, client health, and business throughput.
- Record exact commands in runbooks so responders do not improvise under pressure.

## Security notes

The lab intentionally uses PLAINTEXT for approachability. See:

- [docs/security-notes.md](./docs/security-notes.md)
- [docs/acl-examples.md](./docs/acl-examples.md)

These files show SSL placeholders, SASL comments, and ACL examples without turning the starter lab into a certificate-management project.
