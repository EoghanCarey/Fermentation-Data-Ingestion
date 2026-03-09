"""Pydantic models for fermentation readings."""

from datetime import datetime
from pydantic import BaseModel, Field


class ReadingPayload(BaseModel):
    """Payload shape from MQTT (fermentors/{id}/temperature or /ph)."""
    fermentor_id: str = Field(..., description="e.g. fermentor-1")
    metric: str = Field(..., description="temperature or ph")
    value: float = Field(..., description="Sensor value")
    timestamp: str = Field(..., description="ISO8601 UTC timestamp")


class ReadingOut(BaseModel):
    """Single reading as returned by API / WebSocket."""
    fermentor_id: str
    metric: str
    value: float
    timestamp: str

    class Config:
        from_attributes = True
