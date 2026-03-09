# Fermentation Data Ingestion & Dashboard

## Overview

This project implements a data ingestion service that subscribes to MQTT topics for fermentation sensor data and persists readings to a database. It includes a real-time web dashboard to visualize live-updating plots for each fermentor.

This is a learning/evaluation project focused on demonstrating engineering thinking and design decisions rather than a production system.

## Context

At Colorifix, we operate an IoT system that collects data from fermentors installed at client sites. Fermentation data (temperature, pH, etc.) is published via MQTT to a cloud-hosted broker. This project builds a local simulation of that pipeline: subscribe to MQTT, persist to database, and visualize in real-time.

## Tech Stack & Design Decisions

### Backend: Python + FastAPI
- **Why Python**: Rapid development, excellent async/await support via FastAPI, strong ecosystem for data handling (MQTT, SQLite, WebSocket)
- **Why FastAPI**: Modern, async-first framework; automatic API documentation; excellent WebSocket support
- **MQTT Client**: paho-mqtt (synchronous, runs in daemon thread)
- **Database**: SQLite (zero operational overhead, self-contained)
- **Async/Threading Strategy**: MQTT runs in a dedicated daemon thread to avoid blocking FastAPI's event loop. Messages are handed off to the async event loop via `asyncio.run_coroutine_threadsafe()`

### Frontend: Vue 3 + Vite + Chart.js
- **Why Vue 3**: Declarative, component-based, Composition API for clean reactive logic
- **Why Vite**: Fast dev server, minimal build overhead
- **Why Chart.js**: Lightweight, good for time-series data, smooth updates
- **Real-time Updates**: WebSocket connection to backend; new readings push instantly to UI

### Database: SQLite
- **Design**: Single `readings` table with schema:
  ```sql
  CREATE TABLE readings (
    id INTEGER PRIMARY KEY,
    fermentor_id TEXT,
    metric TEXT,
    value REAL,
    timestamp INTEGER
  );
  CREATE INDEX idx_recent ON readings(fermentor_id, timestamp DESC);
  ```
- **Rationale**: Simple, self-contained (no extra services), sufficient for this scale. All readings are stored; the frontend queries the last N points per fermentor

## Architecture

```
Data Generator (MQTT Publisher)
    ↓
MQTT Broker (localhost:1883)
    ↓
Backend (Python FastAPI)
├─ MQTT Client (daemon thread) → subscribes to fermentors/#
├─ SQLite Database → persists all readings
└─ WebSocket Server → broadcasts new readings to clients
    ↑
Frontend (Vue 3 + Chart.js)
├─ REST API → fetch historical data on load
└─ WebSocket → receive real-time updates
```

---

## What I Prioritized

1. **Simplicity**: Single table schema, no complex joins or relationships
2. **Real-time UX**: WebSocket push instead of polling for instant updates
3. **Async Throughout**: Non-blocking backend (except MQTT, which runs in thread)
4. **Clarity**: Code is readable and self-documenting (`backend/`, `frontend/` separation)

## What I Cut / What Could Be Improved

### Backend
- **No authentication** - Hard-coded to localhost only. In production, add JWT tokens, API keys, or OAuth
- **No data validation** - Trusting MQTT messages are well-formed. Add schema validation (Pydantic already imported for endpoints)
- **Single database connection** - Works fine for demo; production would use connection pooling (aiosqlite supports this)
- **No error recovery** - If MQTT broker drops, the thread doesn't reconnect automatically. Should add exponential backoff + reconnect logic
- **No data pruning** - Database grows unbounded. Production would archive old data or implement retention policies
- **Limited query API** - Could add aggregations (min/max/avg per time window), filtering, pagination

### Frontend
- **No error handling UI** - Silent failures if WebSocket drops. Should show connection status, auto-reconnect with feedback
- **Hard-coded fermentor count (3)** - Discovers fermentors from API, but UI assumes exactly 3 charts. Refactor to dynamic grid
- **Limited time window** - Keeps last 100 points by default. Interactive zoom/pan would be better
- **No data exporting** - Can't export historical data to CSV/JSON for offline analysis
- **Minimal responsiveness** - Works on desktop; mobile layout needs work
- **No dark mode** - UI is functional but basic styling

### Deployment & DevOps
- **Dev-only setup** - Vite dev server, no production build guidance
- **No Docker** - Each service should have a Dockerfile for easy deployment
- **No CI/CD** - No tests, linting, or automated builds
- **No logging** - Basic prints only; structured logging (e.g., Python's `logging` + Sentry) would help

---

## Assumptions & Decisions

1. **MQTT topics are well-formed** as `fermentors/<id>/<metric>` with numeric payloads
2. **Fermentors are identified by ID in the topic path** - not as a separate field
3. **All readings are equally important** - no prioritization or sampling
4. **Timestamps are generated server-side** (not from sensor) to avoid clock skew
5. **The local MQTT broker is always available** - no graceful degradation for offline scenarios
6. **Vue frontend is the only client** - no mobile app, CLI tools, etc.
7. **SQLite is sufficient** - no need for distributed database or replication
8. **Python/FastAPI performance is acceptable** - no need for Go's concurrency overhead (yet)

---
