# Basic security notes

This lab runs in `PLAINTEXT` mode so a beginner can focus on operations first.

Production-oriented placeholders:

```properties
# SSL placeholders
ssl.keystore.location=/etc/kafka/secrets/kafka.keystore.jks
ssl.keystore.password=${KAFKA_KEYSTORE_PASSWORD}
ssl.truststore.location=/etc/kafka/secrets/kafka.truststore.jks
ssl.truststore.password=${KAFKA_TRUSTSTORE_PASSWORD}

# SASL placeholder
sasl.enabled.mechanisms=SCRAM-SHA-512
sasl.mechanism.inter.broker.protocol=SCRAM-SHA-512
```

Example ACL commands:

```bash
kafka-acls --bootstrap-server localhost:19092 \
  --add --allow-principal User:orders-producer \
  --operation Write --topic orders

kafka-acls --bootstrap-server localhost:19092 \
  --add --allow-principal User:orders-service \
  --operation Read --topic orders \
  --group orders-service
```

Interview reminder:

- SSL encrypts traffic.
- SASL authenticates clients.
- ACLs authorize actions after identity is known.
