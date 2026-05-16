import random
import time

from common import GracefulRunner, build_consumer, build_producer, dlq_event, publish_with_retry


def main():
    runner = GracefulRunner("payment-consumer")
    consumer = build_consumer("payments", "payment-service")
    producer = build_producer()

    try:
        while runner.running:
            for message in consumer:
                event = message.value
                try:
                    if random.random() < 0.15:
                        raise RuntimeError("simulated payment gateway timeout")
                    notification_event = {
                        "event_id": event["event_id"],
                        "event_type": "payment_completed",
                        "order_id": event["order_id"],
                        "customer_id": event["customer_id"],
                        "status": "approved",
                    }
                    if not publish_with_retry(producer, "notifications", notification_event, runner.logger):
                        raise RuntimeError("notification publish retries exhausted")
                    consumer.commit()
                    runner.logger.info("payment_processed order_id=%s", event["order_id"])
                except Exception as exc:
                    runner.logger.exception("payment_processing_failed event_id=%s", event.get("event_id"))
                    publish_with_retry(
                        producer,
                        "dead-letter-queue",
                        dlq_event(event, str(exc), "payments"),
                        runner.logger,
                    )
                    consumer.commit()
            time.sleep(0.1)
    finally:
        consumer.close()
        producer.flush(timeout=10)
        producer.close(timeout=10)
        runner.logger.info("payment_consumer_stopped")


if __name__ == "__main__":
    main()
