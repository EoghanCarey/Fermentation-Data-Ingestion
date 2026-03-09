
# Backend - Fermentation Data Ingestion API

## Overview

FastAPI-based backend service that:
- Subscribes to MQTT topics to collect fermentation sensor data
- Stores readings in SQLite database
- Provides REST API endpoints for data retrieval
- Broadcasts real-time updates via WebSocket to connected clients

## Features

- **MQTT Integration** - Subscribes to `fermentors/#` topic for temperature and pH readings
- **SQLite Database** - Persistent storage of all fermentation readings
- **REST API** - FastAPI endpoints for accessing fermentor data
- **WebSocket Support** - Real-time data broadcasting to frontend clients
- **Async Processing** - Non-blocking I/O operations for high performance

## Prerequisites

- Python 3.8+
- Virtual environment (venv)
- MQTT broker running (configured via environment or default localhost)

## Installation & Setup

```bash
# Create virtual environment
python -m venv .venv

# Activate virtual environment (Windows)
.venv\Scripts\activate

# Install dependencies
pip install -r needed_packages.txt
```

## Running the Server

```bash
# Start the backend server
uvicorn app.main:app

# Or with auto-reload for development
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`  
API documentation (Swagger UI): `http://localhost:8000/docs`

## Project Structure

```
app/
├── main.py              # FastAPI application setup and routes
├── models.py            # Pydantic models for data validation
├── database.py          # SQLite database operations
├── mqtt_client.py       # MQTT subscriber and message handler
├── websocket_manager.py # WebSocket connection management
└── __init__.py
```

## Core Modules

### `main.py`
- FastAPI application initialization
- REST API endpoint definitions
- Startup/shutdown event handlers

### `mqtt_client.py`
- Connects to MQTT broker
- Subscribes to `fermentors/#` topics
- Parses incoming messages and forwards to database and WebSocket

### `database.py`
- Creates and manages SQLite database (`fermentation.db`)
- Handles reading insertions and queries
- Provides async database operations

### `models.py`
- Pydantic models for request/response validation
- Fermentor data model definitions

### `websocket_manager.py`
- Manages active WebSocket connections
- Broadcasts new readings to all connected clients

## Database

- **Location**: `fermentation.db` (in the backend directory)
- **Auto-created** on first run
- Stores fermentor ID, temperature, pH, and timestamp for each reading

## Dependencies

- **fastapi** - Web framework
- **uvicorn** - ASGI server
- **paho-mqtt** - MQTT client
- **aiosqlite** - Async SQLite driver
- **python-multipart** - Multipart form support

## API Endpoints

See Swagger UI at `http://localhost:8000/docs` for complete API documentation.

## Configuration

MQTT connection settings can be configured via environment variables or modified in `mqtt_client.py`.

## Troubleshooting

- **Database locked error**: Ensure only one instance of the backend is running
- **MQTT connection failed**: Verify MQTT broker is running and accessible
- **WebSocket errors**: Check that frontend is connecting to correct backend URL
