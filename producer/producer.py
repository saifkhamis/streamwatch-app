import json
import random
import signal
import time
import uuid
from datetime import datetime, timezone

from confluent_kafka import Producer, KafkaException

import config

ACTIONS = [
    ("click", 0.40),
    ("page_view", 0.25),
    ("purchase", 0.10),
    ("signup", 0.05),
    ("logout", 0.10),
    ("search", 0.10),
]
ACTION_NAMES = [a[0] for a in ACTIONS]
ACTION_WEIGHTS = [a[1] for a in ACTIONS]

PAGES = ["/home", "/products", "/cart", "/checkout", "/profile", "/search", "/about"]

_running = True


def _shutdown(sig, frame):
    global _running
    _running = False


signal.signal(signal.SIGINT, _shutdown)
signal.signal(signal.SIGTERM, _shutdown)


def make_event() -> dict:
    return {
        "event_id": str(uuid.uuid4()),
        "user_id": random.randint(1, 100_000),
        "action": random.choices(ACTION_NAMES, weights=ACTION_WEIGHTS, k=1)[0],
        "page": random.choice(PAGES),
        "session_id": str(uuid.uuid4()),
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z",
    }


def build_producer(retries: int = 5) -> Producer:
    delay = 1.0
    for attempt in range(1, retries + 1):
        try:
            p = Producer({
                "bootstrap.servers": config.KAFKA_BROKER,
                "queue.buffering.max.messages": 500_000,
                "queue.buffering.max.ms": 100,
                "batch.num.messages": 5000,
                "compression.type": "lz4",
            })
            # Trigger metadata fetch to confirm connectivity
            p.list_topics(timeout=10)
            print(f"[Producer] Connected to Kafka at {config.KAFKA_BROKER}")
            return p
        except KafkaException as exc:
            print(f"[Producer] Kafka not ready (attempt {attempt}/{retries}): {exc}")
            if attempt == retries:
                raise
            time.sleep(delay)
            delay = min(delay * 2, 30)


def delivery_report(err, msg):
    if err:
        print(f"[Producer] Delivery error: {err}")


def run():
    producer = build_producer()

    spike_cycle = config.SPIKE_INTERVAL_SECONDS
    spike_duration = config.SPIKE_DURATION_SECONDS
    cycle_start = time.monotonic()
    in_spike = False
    spike_start = 0.0

    sent_this_second = 0
    second_start = time.monotonic()

    while _running:
        now = time.monotonic()
        elapsed_in_cycle = now - cycle_start

        # Determine mode
        if not in_spike and elapsed_in_cycle >= spike_cycle:
            in_spike = True
            spike_start = now
            cycle_start = now  # reset cycle timer

        if in_spike and (now - spike_start) >= spike_duration:
            in_spike = False

        target_rate = config.SPIKE_RATE if in_spike else config.BASE_RATE
        mode = "spike" if in_spike else "normal"

        # Apply ±20% jitter to normal mode only
        if not in_spike:
            jitter = random.uniform(0.8, 1.2)
            target_rate = int(target_rate * jitter)

        # Send one event
        event = make_event()
        producer.produce(
            config.KAFKA_TOPIC,
            key=str(event["user_id"]),
            value=json.dumps(event).encode("utf-8"),
            callback=delivery_report,
        )
        sent_this_second += 1

        # Poll to trigger delivery callbacks
        producer.poll(0)

        # Rate limiting: sleep between events
        sleep_time = 1.0 / target_rate
        time.sleep(sleep_time)

        # Print stats every second
        elapsed_sec = now - second_start
        if elapsed_sec >= 1.0:
            print(
                f"[Producer] Sent {sent_this_second} events in last second | Mode: {mode}",
                flush=True,
            )
            sent_this_second = 0
            second_start = time.monotonic()

    print("[Producer] Shutting down, flushing remaining messages...")
    producer.flush(timeout=10)
    print("[Producer] Done.")


if __name__ == "__main__":
    run()
