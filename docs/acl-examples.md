# ACL examples

```bash
# Producer can write only to orders
kafka-acls --bootstrap-server localhost:19092 \
  --add --allow-principal User:orders-producer \
  --operation Write \
  --topic orders

# Consumer can read orders and join its group
kafka-acls --bootstrap-server localhost:19092 \
  --add --allow-principal User:orders-service \
  --operation Read \
  --topic orders \
  --group orders-service
```
