# Fermentation Data Ingestion & Dashboard

A complete end-to-end solution for monitoring fermentation processes in real-time:
- **Data Generator** - MQTT simulator that generates temperature and pH readings for 3 fermentors
- **Backend Service** - Python FastAPI application that subscribes to MQTT, persists data to SQLite, and serves REST API + WebSocket
- **Frontend Dashboard** - Vue 3 web dashboard with live-updating charts for each fermentor

## System Architecture

```
MQTT Simulator (Fermentation-Data-Generator)
    ↓
    └─→ MQTT Broker (localhost:1883)
           ↓
Backend Service (Python FastAPI)
    ├─→ MQTT Client (subscribes to fermentors/#)
    ├─→ SQLite Database (fermentation.db)
    └─→ WebSocket Server (broadcasts updates)
           ↑
           └─ Frontend Dashboard (Vue 3)
                ├─ REST API (fetch initial data)
                └─ WebSocket (real-time updates)
```
---

## Key Features

- **Real-time Data Ingestion** - MQTT client subscribes to fermentor sensor data
- **Persistent Storage** - SQLite database automatically stores all readings
- **REST API** - Query fermentor data via HTTP endpoints
- **Live Dashboard** - Vue 3 web interface with real-time chart updates
- **WebSocket Streaming** - Push-based updates for instant UI refresh
- **Multi-Fermentor Support** - Monitor multiple fermentors simultaneously

---

## Documentation

- **[Backend README](backend/README.md)** - Installation, setup, API endpoints, architecture
- **[Frontend README](frontend/README.md)** - Setup, components, configuration, deployment

---

## Design Decisions

- **Backend language**: Python to align with the existing generator and to ship quickly with FastAPI, paho-mqtt, and aiosqlite.
- **Database**: SQLite so the solution runs with no extra services. Schema: single `readings` table (fermentor_id, metric, value, timestamp) with an index for recent queries.
- **Live updates**: WebSocket push from backend to frontend when a new reading is stored, so the UI updates without polling.
- **MQTT in a thread**: paho-mqtt is synchronous and blocking; it runs in a daemon thread. Incoming messages are handed off to the async FastAPI loop via `asyncio.run_coroutine_threadsafe` so DB and WebSocket code stay async.
- **Frontend**: Vue 3 (Composition API), Vite, Chart.js with `vue-chartjs`. Each fermentor has two series (temperature, pH); the last N points are kept per series for performance. Vite dev proxy forwards `/api` and `/ws` to the backend.

---