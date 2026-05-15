CREATE EXTENSION IF NOT EXISTS timescaledb;

CREATE TABLE IF NOT EXISTS events (
  id BIGSERIAL,
  user_id INT NOT NULL,
  action TEXT NOT NULL,
  page TEXT NOT NULL,
  session_id TEXT NOT NULL,
  timestamp TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

SELECT create_hypertable('events', 'timestamp', if_not_exists => TRUE);

CREATE INDEX IF NOT EXISTS idx_events_action ON events (action, timestamp DESC);

CREATE TABLE IF NOT EXISTS window_aggregates (
  window_start TIMESTAMPTZ NOT NULL,
  window_end TIMESTAMPTZ NOT NULL,
  total_events INT NOT NULL,
  events_per_second FLOAT NOT NULL,
  action_counts JSONB NOT NULL,
  is_anomaly BOOLEAN NOT NULL DEFAULT FALSE,
  anomaly_zscore FLOAT,
  anomaly_action TEXT
);

SELECT create_hypertable('window_aggregates', 'window_start', if_not_exists => TRUE);
