import json
import logging
import os
import signal
import time
from datetime import datetime, timezone

from kafka import KafkaConsumer, KafkaProducer
from kafka.errors import KafkaError


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)


class GracefulRunner:
    def __init__(self, logger_name):
        self.logger = logging.getLogger(logger_name)
        self.running = True
        signal.signal(signal.SIGTERM, self._shutdown)
        signal.signal(signal.SIGINT, self._shutdown)

    def _shutdown(self, signum, frame):
        self.logger.info("shutdown_requested signal=%s", signum)
        self.running = False


def bootstrap_servers():
    return os.getenv("BOOTSTRAP_SERVERS", "localhost:19092").split(",")


def build_consumer(topic, group_id):
    return KafkaConsumer(
        topic,
        bootstrap_servers=bootstrap_servers(),
        group_id=group_id,
        enable_auto_commit=False,
        auto_offset_reset="earliest",
        value_deserializer=lambda value: json.loads(value.decode("utf-8")),
        consumer_timeout_ms=1000,
    )


def build_producer():
    return KafkaProducer(
        bootstrap_servers=bootstrap_servers(),
        value_serializer=lambda value: json.dumps(value).encode("utf-8"),
        retries=5,
        retry_backoff_ms=500,
        acks="all",
    )


def publish_with_retry(producer, topic, payload, logger, attempts=3):
    for attempt in range(1, attempts + 1):
        try:
            metadata = producer.send(topic, payload).get(timeout=10)
            logger.info(
                "published topic=%s partition=%s offset=%s event_id=%s",
                metadata.topic,
                metadata.partition,
                metadata.offset,
                payload.get("event_id"),
            )
            return True
        except KafkaError:
            logger.exception("publish_retry topic=%s attempt=%s", topic, attempt)
            time.sleep(attempt)
    return False


def dlq_event(original_event, error_message, source_topic):
    return {
        "event_id": original_event.get("event_id"),
        "source_topic": source_topic,
        "failed_at": datetime.now(timezone.utc).isoformat(),
        "error_message": error_message,
        "payload": original_event,
    }
