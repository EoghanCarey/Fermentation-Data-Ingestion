"""MQTT subscriber: fermentors/# -> persist to DB and broadcast via WebSocket."""

import asyncio
import json
import logging
import os
import time
from typing import Callable, Awaitable

import paho.mqtt.client as mqtt

from app.database import insert_reading_sync
from app.websocket_manager import manager as ws_manager

logger = logging.getLogger("mqtt")

# Prefer 127.0.0.1 so Docker port mapping on Windows (IPv4) is reached reliably
BROKER_HOST = os.environ.get("MQTT_HOST", "127.0.0.1")
BROKER_PORT = int(os.environ.get("MQTT_PORT", "1883"))
TOPIC = "fermentors/#"
RECONNECT_DELAY = 5

# Main event loop (set by FastAPI lifespan) so MQTT thread can schedule coroutines
_main_loop: asyncio.AbstractEventLoop | None = None
_shutdown = False
_current_client: mqtt.Client | None = None

# Counters for debugging (updated from MQTT thread)
messages_received = 0
messages_persisted = 0


def set_main_loop(loop: asyncio.AbstractEventLoop) -> None:
    global _main_loop
    _main_loop = loop


def _on_connect(client: mqtt.Client, _userdata, _flags, reason_code, _properties) -> None:
    if reason_code == 0:
        client.subscribe(TOPIC, qos=1)
        logger.info("MQTT connected and subscribed to %s", TOPIC)
    else:
        logger.warning("MQTT connect failed, reason_code=%s (will retry)", reason_code)
        client.disconnect()


def _on_message(
    _client: mqtt.Client,
    _userdata,
    msg: mqtt.MQTTMessage,
    on_reading: Callable[[dict], Awaitable[None]] | None = None,
) -> None:
    global messages_received, messages_persisted
    messages_received += 1
    try:
        payload = json.loads(msg.payload.decode())
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        logger.warning("Invalid MQTT payload on %s: %s", msg.topic, e)
        return
    fermentor_id = payload.get("fermentor_id")
    metric = payload.get("metric")
    value = payload.get("value")
    timestamp = payload.get("timestamp")
    if not all([fermentor_id, metric, value is not None, timestamp]):
        logger.warning("Missing fields in payload: fermentor_id=%s metric=%s value=%s timestamp=%s",
                       fermentor_id, metric, value, timestamp)
        return
    reading = {
        "fermentor_id": fermentor_id,
        "metric": metric,
        "value": float(value),
        "timestamp": timestamp,
    }
    # Persist synchronously in this thread so DB never depends on main loop
    try:
        insert_reading_sync(
            fermentor_id=reading["fermentor_id"],
            metric=reading["metric"],
            value=reading["value"],
            timestamp=reading["timestamp"],
        )
        messages_persisted += 1
        if messages_persisted <= 3 or messages_persisted % 50 == 0:
            logger.info("Persisted %s %s=%.3f (%s)", fermentor_id, metric, reading["value"], timestamp)
    except Exception as e:
        logger.exception("DB insert failed: %s", e)
        return
    # Broadcast to WebSocket clients via main loop
    if _main_loop and _main_loop.is_running():
        asyncio.run_coroutine_threadsafe(_broadcast_reading(reading, on_reading), _main_loop)
    else:
        logger.warning("No event loop available, skipping WebSocket broadcast")


async def _broadcast_reading(
    reading: dict,
    on_reading: Callable[[dict], Awaitable[None]] | None = None,
) -> None:
    """Broadcast reading to WebSocket clients (called on main loop)."""
    try:
        await ws_manager.broadcast_reading(reading)
        if on_reading:
            await on_reading(reading)
    except Exception as e:
        logger.exception("WebSocket broadcast failed: %s", e)


def create_mqtt_client(
    host: str | None = None,
    port: int | None = None,
    on_reading: Callable[[dict], Awaitable[None]] | None = None,
) -> mqtt.Client:
    """Build and wire MQTT client; does not start the loop (call start_mqtt_loop)."""
    host = host or BROKER_HOST
    port = port or BROKER_PORT
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.on_connect = _on_connect
    client.on_message = lambda c, u, m: _on_message(c, u, m, on_reading)
    client.connect(host, port, keepalive=60)
    return client


def request_shutdown() -> None:
    global _shutdown
    _shutdown = True
    if _current_client:
        try:
            _current_client.loop_stop()
            _current_client.disconnect()
        except Exception:
            pass


def run_mqtt_loop_with_reconnect() -> None:
    """Run MQTT client with reconnect: if connect fails or connection drops, retry after delay."""
    global _current_client
    host = BROKER_HOST
    port = BROKER_PORT
    while not _shutdown:
        try:
            logger.info("Connecting to MQTT broker at %s:%s ...", host, port)
            client = create_mqtt_client()
            _current_client = client
            client.loop_forever()
        except Exception as e:
            logger.warning("MQTT connection error: %s. Reconnecting in %ss ...", e, RECONNECT_DELAY)
        else:
            if not _shutdown:
                logger.info("MQTT loop ended, reconnecting in %ss ...", RECONNECT_DELAY)
        _current_client = None
        if _shutdown:
            break
        time.sleep(RECONNECT_DELAY)
