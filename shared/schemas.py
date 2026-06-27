 # Pydantic schemas = the shape of data passed between modules.
# Everyone imports TelemetryPoint, TripReport etc. from here.
# NEVER define data shapes inside individual modules.

from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class TelemetryPoint(BaseModel):
    timestamp: datetime
    speed_kmh: float
    rpm: float
    throttle_percent: float
    brake_pressure: float
    engine_temp_celsius: float
    battery_voltage: float
    fuel_level_percent: float
    gear: int


class DrivingEvent(BaseModel):
    event_type: str          # "harsh_brake", "overspeed", "aggressive_acc"
    timestamp: datetime
    value: float             # the actual reading that triggered it
    threshold: float         # what the limit was


class TripReport(BaseModel):
    trip_id: str
    start_time: datetime
    end_time: datetime
    duration_minutes: float
    avg_speed_kmh: float
    max_speed_kmh: float
    harsh_brake_count: int
    aggressive_acc_count: int
    overspeed_count: int
    driving_score: float
    fuel_efficiency_score: float
    events: list[DrivingEvent]


class HealthStatus(BaseModel):
    trip_id: str
    battery_health_percent: float
    engine_health_percent: float
    overall_health_percent: float
    risk_level: str          # "low", "medium", "high"
    alerts: list[str]


class AIReport(BaseModel):
    trip_id: str
    summary: str
    safety_feedback: str
    efficiency_feedback: str
    maintenance_advice: str
    improvement_tips: list[str]
    generated_at: datetime
