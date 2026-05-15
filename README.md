# StreamWatch

A production-ready real-time event analytics dashboard. A Python producer generates thousands of fake user events per second, Apache Kafka buffers them, a Python processor aggregates them into 5-second windows and detects anomalies via rolling z-scores, and a React dashboard shows everything updating live over WebSockets.

---

## Architecture

```
┌─────────────┐     ┌───────────┐     ┌─────────────┐     ┌──────────────┐
│   Producer  │────▶│   Kafka   │────▶│  Processor  │────▶│ TimescaleDB  │
│ 300 ev/sec  │     │  (queue)  │     │ (5s windows)│     │ (storage)    │
└─────────────┘     └───────────┘     └──────┬──────┘     └──────────────┘
                                             │
                                             ▼
                                       ┌───────────┐
                                       │   Redis   │
                                       │  (cache)  │
                                       └─────┬─────┘
                                             │
                                       ┌─────▼─────┐     ┌──────────────┐
                                       │  FastAPI  │────▶│    React     │
                                       │(WebSocket)│     │  Dashboard   │
                                       └───────────┘     └──────────────┘
```

### How each piece works

| Component | Role |
|-----------|------|
| **Producer** | Generates fake `click / purchase / signup / logout / page_view / search` events at 100–500 ev/sec, spiking to 2 500 ev/sec every 2 minutes |
| **Kafka** | Durable message queue; decouples producer from processor |
| **Processor** | Reads Kafka in 5-second tumbling windows, aggregates counts, scores for anomalies, bulk-inserts into TimescaleDB, and caches in Redis |
| **TimescaleDB** | Postgres with the TimescaleDB extension; hypertable partitioning for fast time-range queries |
| **Redis** | Holds the latest window aggregate (`streamwatch:latest`) and a circular history list (`streamwatch:history`) so the API never touches the DB on the hot path |
| **FastAPI** | WebSocket server; a background task reads Redis every second and pushes JSON to every connected browser |
| **React** | Pure WebSocket consumer; never polls. Renders live charts, anomaly banners, and an event log |

### Anomaly detection

The processor keeps a rolling list of the last 20 window rates. For each new window it computes:

```
z = (current_rate - mean) / std_dev
```

If `z > 2.0` and at least 5 windows of history exist, the window is flagged as an anomaly. The same z-score check runs per action type so the dashboard can report *which* action spiked.

---

## Quickstart

```bash
git clone https://github.com/saifkhamis/streamwatch
cd streamwatch
cp .env.example .env
docker compose up --build
# Open http://localhost:3000
```

Within **30 seconds** the dashboard shows live event rates updating every second.  
Within **2 minutes** the producer triggers its first spike and a red anomaly alert appears.

> **Requirements:** Docker ≥ 24 and Docker Compose V2 (`docker compose`, not `docker-compose`).

---

## Services and ports

| Service | Port | Notes |
|---------|------|-------|
| React dashboard | 3000 | `http://localhost:3000` |
| FastAPI / WebSocket | 8000 | `ws://localhost:8000/ws` · REST at `/api/*` |
| TimescaleDB | 5432 | user `streamwatch`, password `streamwatch`, db `streamwatch` |
| Redis | 6379 | no auth |
| Kafka | 9092 | PLAINTEXT on localhost |
| Zookeeper | 2181 | internal use |

---

## REST endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/health` | `{"status":"ok"}` |
| GET | `/api/history?limit=60` | Last N window aggregates from TimescaleDB |
| GET | `/api/anomalies?limit=20` | Last N anomaly windows |
| GET | `/api/stats` | All-time totals and uptime |

---

## WebSocket message format

```json
{
  "type": "stats_update",
  "timestamp": "2026-05-14T21:00:00.000Z",
  "window": {
    "start": "2026-05-14T20:59:55.000Z",
    "end":   "2026-05-14T21:00:00.000Z",
    "total_events": 1500,
    "events_per_second": 300.0,
    "action_counts": {
      "click": 600, "page_view": 375, "purchase": 150,
      "signup": 75, "logout": 150, "search": 150
    },
    "is_anomaly": false,
    "anomaly_zscore": 0.4,
    "anomaly_action": null
  },
  "totals": {
    "total_events_all_time": 450000,
    "total_anomalies": 3,
    "uptime_seconds": 1500
  }
}
```

On first connection the server also sends a `{"type":"history","windows":[...]}` message with the last 60 windows so the chart is never empty.

---

## Project layout

```
streamwatch/
├── docker-compose.yml
├── .env.example
├── db/init.sql          ← TimescaleDB schema
├── producer/            ← event generator
├── processor/           ← Kafka consumer + aggregator + anomaly detector
├── api/                 ← FastAPI WebSocket server + REST routes
└── frontend/            ← React 18 + Recharts dashboard
```

---

## Tuning

Edit these env vars in `docker-compose.yml` (or `.env`) and re-run `docker compose up`:

| Variable | Default | Effect |
|----------|---------|--------|
| `BASE_RATE` | 300 | Normal events/sec |
| `SPIKE_RATE` | 2500 | Spike events/sec |
| `SPIKE_INTERVAL_SECONDS` | 120 | Seconds between spikes |
| `WINDOW_SECONDS` | 5 | Aggregation window size |
| `ANOMALY_ZSCORE_THRESHOLD` | 2.0 | Sensitivity (lower = more alerts) |
