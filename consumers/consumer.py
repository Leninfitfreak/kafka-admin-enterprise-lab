import os
import random
import time

from common import GracefulRunner, build_consumer, build_producer, dlq_event, publish_with_retry


def main():
    runner = GracefulRunner("orders-consumer")
    consumer = build_consumer("orders", "orders-service")
    producer = build_producer()

    try:
        while runner.running:
            for message in consumer:
                event = message.value
                try:
                    # A small failure rate keeps DLQ and retry practice visible in the lab.
                    if random.random() < 0.10:
                        raise RuntimeError("simulated order validation failure")
                    payment_event = {
                        "event_id": event["event_id"],
                        "event_type": "payment_requested",
                        "order_id": event["order_id"],
                        "customer_id": event["customer_id"],
                        "amount": event["amount"],
                        "currency": event["currency"],
                    }
                    if not publish_with_retry(producer, "payments", payment_event, runner.logger):
                        raise RuntimeError("payment publish retries exhausted")
                    consumer.commit()
                    runner.logger.info("order_processed order_id=%s", event["order_id"])
                except Exception as exc:
                    runner.logger.exception("order_processing_failed event_id=%s", event.get("event_id"))
                    publish_with_retry(
                        producer,
                        "dead-letter-queue",
                        dlq_event(event, str(exc), "orders"),
                        runner.logger,
                    )
                    consumer.commit()
            time.sleep(0.1)
    finally:
        consumer.close()
        producer.flush(timeout=10)
        producer.close(timeout=10)
        runner.logger.info("orders_consumer_stopped")


if __name__ == "__main__":
    main()
