# SQLAlchemy ORM models = the actual database tables.
# Run create_all() once to create tables in PostgreSQL.

from sqlalchemy import Column, String, Float, Integer, DateTime, Text
from sqlalchemy.dialects.postgresql import JSONB
from shared.db import Base
import uuid
from datetime import datetime


class Trip(Base):
    __tablename__ = "trips"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    start_time = Column(DateTime, default=datetime.utcnow)
    end_time = Column(DateTime, nullable=True)
    status = Column(String, default="active")   # "active" or "completed"


class TelemetryLog(Base):
    __tablename__ = "telemetry_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    trip_id = Column(String, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    speed_kmh = Column(Float)
    rpm = Column(Float)
    throttle_percent = Column(Float)
    brake_pressure = Column(Float)
    engine_temp_celsius = Column(Float)
    battery_voltage = Column(Float)
    fuel_level_percent = Column(Float)
    gear = Column(Integer)


class TripReportDB(Base):
    __tablename__ = "trip_reports"

    id = Column(Integer, primary_key=True, autoincrement=True)
    trip_id = Column(String, nullable=False)
    driving_score = Column(Float)
    harsh_brake_count = Column(Integer)
    aggressive_acc_count = Column(Integer)
    overspeed_count = Column(Integer)
    avg_speed_kmh = Column(Float)
    max_speed_kmh = Column(Float)
    fuel_efficiency_score = Column(Float)
    events_json = Column(JSONB)              # stores list of DrivingEvent dicts
    created_at = Column(DateTime, default=datetime.utcnow)


class VehicleHealthDB(Base):
    __tablename__ = "vehicle_health"

    id = Column(Integer, primary_key=True, autoincrement=True)
    trip_id = Column(String, nullable=False)
    battery_health_percent = Column(Float)
    engine_health_percent = Column(Float)
    overall_health_percent = Column(Float)
    risk_level = Column(String)
    alerts_json = Column(JSONB)
    created_at = Column(DateTime, default=datetime.utcnow)


class AIReportDB(Base):
    __tablename__ = "ai_reports"

    id = Column(Integer, primary_key=True, autoincrement=True)
    trip_id = Column(String, nullable=False)
    summary = Column(Text)
    safety_feedback = Column(Text)
    efficiency_feedback = Column(Text)
    maintenance_advice = Column(Text)
    improvement_tips_json = Column(JSONB)
    generated_at = Column(DateTime, default=datetime.utcnow)
