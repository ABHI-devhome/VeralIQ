import numpy as np
import pandas as pd
from datetime import datetime

from shared.constants import (
    FUEL_EFFICIENCY_IDEAL_SPEED_MIN,
    FUEL_EFFICIENCY_IDEAL_SPEED_MAX,
)
from analytics.events import detect_events
from analytics.scoring import calculate_score


def load_telemetry(trip_id: str) -> list[dict]:
    from shared.db import SessionLocal
    from shared.models import TelemetryLog
    db = SessionLocal()
    try:
        rows = (
            db.query(TelemetryLog)
            .filter(TelemetryLog.trip_id == trip_id)
            .order_by(TelemetryLog.timestamp)
            .all()
        )
        return [{"timestamp": r.timestamp, "speed_kmh": r.speed_kmh, "rpm": r.rpm, "throttle_percent": r.throttle_percent, "brake_pressure": r.brake_pressure, "engine_temp_celsius": r.engine_temp_celsius, "battery_voltage": r.battery_voltage, "fuel_level_percent": r.fuel_level_percent, "gear": r.gear} for r in rows]
    finally:
        db.close()


def calculate_fuel_efficiency(telemetry: list[dict]) -> dict:
    if len(telemetry) < 2:
        return {"fuel_used_percent": 0, "distance_km": 0, "efficiency_score": 0}
    fuel_used = round(max(0, telemetry[0]["fuel_level_percent"] - telemetry[-1]["fuel_level_percent"]), 3)
    avg_speed = np.mean([r["speed_kmh"] for r in telemetry])
    distance_km = round(avg_speed * len(telemetry) / 3600, 3)
    speeds = [r["speed_kmh"] for r in telemetry]
    ideal_count = sum(1 for s in speeds if FUEL_EFFICIENCY_IDEAL_SPEED_MIN <= s <= FUEL_EFFICIENCY_IDEAL_SPEED_MAX)
    return {"fuel_used_percent": fuel_used, "distance_km": distance_km, "efficiency_score": round((ideal_count / len(speeds)) * 100, 1)}


def run_analytics(trip_id: str) -> dict:
    telemetry = load_telemetry(trip_id)
    if not telemetry:
        return {"error": f"No telemetry found for trip_id: {trip_id}"}
    speeds = [r["speed_kmh"] for r in telemetry]
    duration_seconds = len(telemetry)
    events = detect_events(telemetry)
    score_result = calculate_score(total_readings=len(telemetry), hard_brake_count=events["hard_brake_count"], aggressive_accel_count=events["aggressive_accel_count"], overspeed_count=events["overspeed_count"], speed_values=speeds)
    fuel_result = calculate_fuel_efficiency(telemetry)
    mins, secs = duration_seconds // 60, duration_seconds % 60
    return {"trip_id": trip_id, "trip_start": str(telemetry[0]["timestamp"]), "trip_end": str(telemetry[-1]["timestamp"]), "duration": f"{mins}m {secs}s", "duration_seconds": duration_seconds, "avg_speed_kmh": round(float(np.mean(speeds)), 2), "max_speed_kmh": round(float(np.max(speeds)), 2), "hard_brake_count": events["hard_brake_count"], "aggressive_accel_count": events["aggressive_accel_count"], "overspeed_count": events["overspeed_count"], "hard_brakes": events["hard_brakes"], "aggressive_accels": events["aggressive_accels"], "overspeed_events": events["overspeed_events"], "driving_score": score_result["overall_score"], "grade": score_result["grade"], "braking_score": score_result["braking_score"], "acceleration_score": score_result["acceleration_score"], "overspeed_score": score_result["overspeed_score"], "smoothness_score": score_result["smoothness_score"], "fuel_used_percent": fuel_result["fuel_used_percent"], "distance_km": fuel_result["distance_km"], "fuel_efficiency_score": fuel_result["efficiency_score"]}


def print_report(report: dict):
    print("\n" + "=" * 50)
    print("         VehraIQ TRIP REPORT")
    print("=" * 50)
    print(f"Trip ID   : {report['trip_id']}")
    print(f"Duration  : {report['duration']}")
    print(f"Avg Speed : {report['avg_speed_kmh']} km/h")
    print(f"Max Speed : {report['max_speed_kmh']} km/h")
    print("-" * 50)
    print(f"Hard Brakes        : {report['hard_brake_count']}")
    print(f"Aggressive Accels  : {report['aggressive_accel_count']}")
    print(f"Overspeed Events   : {report['overspeed_count']}")
    print("-" * 50)
    print(f"Driving Score      : {report['driving_score']} / 100  [{report['grade']}]")
    print(f"  Braking          : {report['braking_score']}")
    print(f"  Acceleration     : {report['acceleration_score']}")
    print(f"  Overspeed        : {report['overspeed_score']}")
    print(f"  Smoothness       : {report['smoothness_score']}")
    print("-" * 50)
    print(f"Fuel Used          : {report['fuel_used_percent']}%")
    print(f"Distance           : {report['distance_km']} km")
    print(f"Fuel Efficiency    : {report['fuel_efficiency_score']} / 100")
    print("=" * 50 + "\n")