import os

KAFKA_BROKER = os.environ.get("KAFKA_BROKER", "localhost:9092")
KAFKA_TOPIC = os.environ.get("KAFKA_TOPIC", "user-events")
KAFKA_GROUP_ID = os.environ.get("KAFKA_GROUP_ID", "streamwatch-processor")
REDIS_URL = os.environ.get("REDIS_URL", "redis://localhost:6379")
DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    "postgresql://streamwatch:streamwatch@localhost:5432/streamwatch",
)
WINDOW_SECONDS = int(os.environ.get("WINDOW_SECONDS", "5"))
ANOMALY_ZSCORE_THRESHOLD = float(os.environ.get("ANOMALY_ZSCORE_THRESHOLD", "2.0"))
