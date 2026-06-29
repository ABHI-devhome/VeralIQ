import numpy as np
import pandas as pd
from datetime import datetime

from shared.constants import (
    FUEL_EFFICIENCY_IDEAL_SPEED_MIN,
    FUEL_EFFICIENCY_IDEAL_SPEED_MAX,
)
from analytics.events import detect_events
from analytics.scoring import calculate_score
from analytics.weather import get_current_weather
from analytics.assistant import generate_coach_feedback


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


def calculate_fuel_efficiency(df: pd.DataFrame) -> dict:
    if len(df) < 2:
        return {"fuel_used_percent": 0, "distance_km": 0, "efficiency_score": 0}
    fuel_used = round(float(max(0, df["fuel_level_percent"].iloc[0] - df["fuel_level_percent"].iloc[-1])), 3)
    avg_speed = df["speed_kmh"].mean()
    distance_km = round(float(avg_speed * len(df) / 3600), 3)
    
    ideal_count = df["speed_kmh"].between(FUEL_EFFICIENCY_IDEAL_SPEED_MIN, FUEL_EFFICIENCY_IDEAL_SPEED_MAX).sum()
    efficiency_score = round(float((ideal_count / len(df)) * 100), 1)
    
    return {"fuel_used_percent": fuel_used, "distance_km": distance_km, "efficiency_score": efficiency_score}


def run_analytics(trip_id: str) -> dict:
    telemetry = load_telemetry(trip_id)
    if not telemetry:
        return {"error": f"No telemetry found for trip_id: {trip_id}"}
        
    df = pd.DataFrame(telemetry)
    
    duration_seconds = len(df)
    events = detect_events(df)
    score_result = calculate_score(
        total_readings=len(df),
        hard_brake_count=events["hard_brake_count"],
        aggressive_accel_count=events["aggressive_accel_count"],
        overspeed_count=events["overspeed_count"],
        speed_values=df["speed_kmh"]
    )
    fuel_result = calculate_fuel_efficiency(df)
    
    mins, secs = duration_seconds // 60, duration_seconds % 60
    earned_points = int(fuel_result["distance_km"] * 10 * (score_result["overall_score"] / 100))
    weather_condition = get_current_weather()
    
    report_dict = {
        "trip_id": trip_id,
        "trip_start": str(df["timestamp"].iloc[0]),
        "trip_end": str(df["timestamp"].iloc[-1]),
        "duration": f"{mins}m {secs}s",
        "duration_seconds": duration_seconds,
        "avg_speed_kmh": round(float(df["speed_kmh"].mean()), 2),
        "max_speed_kmh": round(float(df["speed_kmh"].max()), 2),
        "hard_brake_count": events["hard_brake_count"],
        "aggressive_accel_count": events["aggressive_accel_count"],
        "overspeed_count": events["overspeed_count"],
        "hard_brakes": events["hard_brakes"],
        "aggressive_accels": events["aggressive_accels"],
        "overspeed_events": events["overspeed_events"],
        "driving_score": score_result["overall_score"],
        "grade": score_result["grade"],
        "braking_score": score_result["braking_score"],
        "acceleration_score": score_result["acceleration_score"],
        "overspeed_score": score_result["overspeed_score"],
        "smoothness_score": score_result["smoothness_score"],
        "fuel_used_percent": float(fuel_result["fuel_used_percent"]),
        "distance_km": float(fuel_result["distance_km"]),
        "fuel_efficiency_score": float(fuel_result["efficiency_score"]),
        "earned_points": earned_points,
        "weather": weather_condition
    }
    
    report_dict["coach_feedback"] = generate_coach_feedback(report_dict, weather_condition)
    return report_dict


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
    print("-" * 50)
    print(f"Weather Context    : {report['weather']}")
    print(f"Points Earned      : {report['earned_points']} XP")
    print("-" * 50)
    print("AI ASSISTANT FEEDBACK:")
    print(report['coach_feedback'])
    print("=" * 50 + "\n")
