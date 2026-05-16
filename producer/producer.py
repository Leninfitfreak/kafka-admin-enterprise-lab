import json
import logging
import os
import random
import signal
import time
import uuid
from datetime import datetime, timezone

from kafka import KafkaProducer
from kafka.errors import KafkaError


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
LOGGER = logging.getLogger("producer")
RUNNING = True


def shutdown_handler(signum, frame):
    global RUNNING
    LOGGER.info("shutdown_requested signal=%s", signum)
    RUNNING = False


def build_producer():
    return KafkaProducer(
        bootstrap_servers=os.getenv("BOOTSTRAP_SERVERS", "localhost:19092").split(","),
        value_serializer=lambda value: json.dumps(value).encode("utf-8"),
        retries=5,
        retry_backoff_ms=500,
        acks="all",
        linger_ms=50,
    )


def build_order_event():
    return {
        "event_id": str(uuid.uuid4()),
        "event_type": "order_created",
        "order_id": f"ORD-{random.randint(100000, 999999)}",
        "customer_id": f"CUST-{random.randint(1000, 9999)}",
        "amount": round(random.uniform(15, 500), 2),
        "currency": "USD",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }


def main():
    signal.signal(signal.SIGTERM, shutdown_handler)
    signal.signal(signal.SIGINT, shutdown_handler)
    topic = os.getenv("ORDERS_TOPIC", "orders")
    interval = float(os.getenv("PRODUCE_INTERVAL_SECONDS", "2"))
    producer = build_producer()

    try:
        while RUNNING:
            event = build_order_event()
            try:
                future = producer.send(topic, value=event)
                metadata = future.get(timeout=10)
                LOGGER.info(
                    "order_created topic=%s partition=%s offset=%s order_id=%s",
                    metadata.topic,
                    metadata.partition,
                    metadata.offset,
                    event["order_id"],
                )
            except KafkaError:
                LOGGER.exception("produce_failed order_id=%s", event["order_id"])
            time.sleep(interval)
    finally:
        # Flush before close so acknowledged records are not lost during shutdown.
        producer.flush(timeout=10)
        producer.close(timeout=10)
        LOGGER.info("producer_stopped")


if __name__ == "__main__":
    main()
