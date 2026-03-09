"""SQLite persistence for fermentation readings."""

import os
import sqlite3
import aiosqlite

_db_dir = os.path.dirname(os.path.abspath(__file__))
_default_db = os.path.join(os.path.dirname(_db_dir), "fermentation.db")
DB_PATH = os.environ.get("FERMENTATION_DB", _default_db)


async def init_db() -> None:
    """Create readings table if it does not exist."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS readings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fermentor_id TEXT NOT NULL,
                metric TEXT NOT NULL,
                value REAL NOT NULL,
                timestamp TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT (datetime('now'))
            )
        """)
        await db.execute(
            "CREATE INDEX IF NOT EXISTS idx_readings_fermentor_metric_time "
            "ON readings(fermentor_id, metric, timestamp)"
        )
        await db.commit()


def insert_reading_sync(fermentor_id: str, metric: str, value: float, timestamp: str) -> None:
    """Insert a single reading (sync, safe to call from MQTT thread)."""
    with sqlite3.connect(DB_PATH) as db:
        db.execute(
            "INSERT INTO readings (fermentor_id, metric, value, timestamp) VALUES (?, ?, ?, ?)",
            (fermentor_id, metric, value, timestamp),
        )
        db.commit()


async def insert_reading(fermentor_id: str, metric: str, value: float, timestamp: str) -> None:
    """Insert a single reading (async, for API use)."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO readings (fermentor_id, metric, value, timestamp) VALUES (?, ?, ?, ?)",
            (fermentor_id, metric, value, timestamp),
        )
        await db.commit()


async def get_recent_readings(
    fermentor_id: str | None = None,
    metric: str | None = None,
    limit: int = 500,
) -> list[dict]:
    """Fetch recent readings, optionally filtered by fermentor and/or metric."""
    query = "SELECT fermentor_id, metric, value, timestamp FROM readings WHERE 1=1"
    params: list = []
    if fermentor_id:
        query += " AND fermentor_id = ?"
        params.append(fermentor_id)
    if metric:
        query += " AND metric = ?"
        params.append(metric)
    query += " ORDER BY timestamp DESC LIMIT ?"
    params.append(limit)

    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(query, params) as cursor:
            rows = await cursor.fetchall()
    return [dict(r) for r in reversed(rows)]  # chronological order
