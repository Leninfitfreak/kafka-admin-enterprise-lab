-- Run with:
-- docker compose exec -T ksqldb-server ksql http://ksqldb-server:8088 < ksqldb/queries.sql

CREATE STREAM orders_stream (
  event_id VARCHAR,
  event_type VARCHAR,
  order_id VARCHAR,
  customer_id VARCHAR,
  amount DOUBLE,
  currency VARCHAR,
  created_at VARCHAR
) WITH (
  KAFKA_TOPIC='orders',
  VALUE_FORMAT='JSON'
);

CREATE TABLE orders_by_customer AS
SELECT
  customer_id,
  COUNT(*) AS total_orders,
  SUM(amount) AS total_amount
FROM orders_stream
WINDOW TUMBLING (SIZE 1 HOUR)
GROUP BY customer_id
EMIT CHANGES;

SELECT
  customer_id,
  COUNT(*) AS orders_last_hour,
  SUM(amount) AS revenue_last_hour
FROM orders_stream
WINDOW TUMBLING (SIZE 1 HOUR)
GROUP BY customer_id
EMIT CHANGES;
