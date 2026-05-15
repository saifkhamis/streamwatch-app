import json
import signal
import time
from datetime import datetime, timezone

from confluent_kafka import Consumer, KafkaError, KafkaException

import aggregator
import cache
import config
import db

_running = True


def _shutdown(sig, frame):
    global _running
    _running = False


signal.signal(signal.SIGINT, _shutdown)
signal.signal(signal.SIGTERM, _shutdown)


def build_consumer(retries: int = 10) -> Consumer:
    delay = 2.0
    for attempt in range(1, retries + 1):
        try:
            c = Consumer({
                "bootstrap.servers": config.KAFKA_BROKER,
                "group.id": config.KAFKA_GROUP_ID,
                "auto.offset.reset": "latest",
                "enable.auto.commit": False,
            })
            c.subscribe([config.KAFKA_TOPIC])
            # Verify connectivity
            c.list_topics(timeout=10)
            print(f"[Consumer] Connected to Kafka, subscribed to {config.KAFKA_TOPIC}")
            return c
        except KafkaException as exc:
            print(f"[Consumer] Kafka not ready (attempt {attempt}/{retries}): {exc}")
            if attempt == retries:
                raise
            time.sleep(delay)


def run():
    # Wait for DB pool to be ready before entering the loop
    db.get_pool()

    consumer = build_consumer()
    window_seconds = config.WINDOW_SECONDS

    try:
        while _running:
            batch: list[dict] = []
            window_start = datetime.now(timezone.utc)
            deadline = time.monotonic() + window_seconds

            # Collect messages for the duration of one window
            while time.monotonic() < deadline and _running:
                remaining = deadline - time.monotonic()
                msg = consumer.poll(timeout=min(remaining, 1.0))

                if msg is None:
                    continue
                if msg.error():
                    if msg.error().code() == KafkaError._PARTITION_EOF:
                        continue
                    print(f"[Consumer] Kafka error: {msg.error()}")
                    continue

                try:
                    event = json.loads(msg.value().decode("utf-8"))
                    batch.append(event)
                except (json.JSONDecodeError, UnicodeDecodeError) as exc:
                    print(f"[Consumer] Bad message: {exc}")

            window_end = datetime.now(timezone.utc)
            total = len(batch)
            print(
                f"[Consumer] Window closed: {total} events in {window_seconds}s",
                flush=True,
            )

            if total > 0:
                window = aggregator.aggregate(batch, window_start, window_end)

                if window["is_anomaly"]:
                    print(
                        f"[Consumer] ANOMALY detected! Z-score={window['zscore']:.2f}"
                        f" action={window.get('anomaly_action')}",
                        flush=True,
                    )

                # Persist then cache — commit offsets only after both succeed
                db.save_events(batch)
                db.save_window(window)
                cache.write_window(window)

            consumer.commit(asynchronous=False)

    finally:
        consumer.close()
        print("[Consumer] Shut down.")


if __name__ == "__main__":
    run()
