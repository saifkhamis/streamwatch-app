import os

KAFKA_BROKER = os.environ.get("KAFKA_BROKER", "localhost:9092")
KAFKA_TOPIC = os.environ.get("KAFKA_TOPIC", "user-events")
BASE_RATE = int(os.environ.get("BASE_RATE", "300"))
SPIKE_RATE = int(os.environ.get("SPIKE_RATE", "2500"))
SPIKE_INTERVAL_SECONDS = int(os.environ.get("SPIKE_INTERVAL_SECONDS", "120"))
SPIKE_DURATION_SECONDS = 15
