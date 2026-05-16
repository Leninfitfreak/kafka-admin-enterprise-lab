import time

from common import GracefulRunner, build_consumer


def main():
    runner = GracefulRunner("notification-consumer")
    consumer = build_consumer("notifications", "notification-service")

    try:
        while runner.running:
            for message in consumer:
                event = message.value
                runner.logger.info(
                    "notification_sent order_id=%s customer_id=%s status=%s",
                    event["order_id"],
                    event["customer_id"],
                    event["status"],
                )
                consumer.commit()
            time.sleep(0.1)
    finally:
        consumer.close()
        runner.logger.info("notification_consumer_stopped")


if __name__ == "__main__":
    main()
