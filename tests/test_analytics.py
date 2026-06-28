# test_analytics.py
# Run this to test Day 3 without needing PostgreSQL.
# Generates fake telemetry in memory and runs the full analytics pipeline.
#
# Run with: python test_analytics.py

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np
from datetime import datetime, timedelta
from analytics.events import detect_events
from analytics.scoring import calculate_score
from analytics.engine import calculate_fuel_efficiency, print_report


def make_fake_telemetry(profile: str = "aggressive", seconds: int = 120) -> list[dict]:
    """Generate fake telemetry in memory — no DB needed for testing."""
    import random

    profiles = {
        "normal":     {"speed": (30, 70),  "fuel_drain": 0.002},
        "aggressive": {"speed": (60, 120), "fuel_drain": 0.006},
        "highway":    {"speed": (80, 110), "fuel_drain": 0.003},
    }
    p = profiles.get(profile, profiles["normal"])
    telemetry = []
    speed = float(random.uniform(*p["speed"]))
    fuel  = 80.0
    base_time = datetime.utcnow()

    for i in range(seconds):
        target = random.uniform(*p["speed"])
        speed  = max(0, speed + np.clip(target - speed, -5, 5))
        fuel   = max(0, fuel - p["fuel_drain"])
        telemetry.append({
            "timestamp":           base_time + timedelta(seconds=i),
            "speed_kmh":           round(speed, 2),
            "rpm":                 round(random.uniform(800, 5000), 1),
            "throttle_percent":    round(random.uniform(10, 100), 1),
            "brake_pressure":      round(random.uniform(0, 80), 1),
            "engine_temp_celsius": round(random.uniform(85, 110), 1),
            "battery_voltage":     round(random.uniform(11.0, 12.9), 3),
            "fuel_level_percent":  round(fuel, 4),
            "gear":                random.randint(1, 6),
        })
    return telemetry


if __name__ == "__main__":
    profile = sys.argv[1] if len(sys.argv) > 1 else "aggressive"
    print(f"\nTesting with profile: {profile}")

    telemetry = make_fake_telemetry(profile=profile, seconds=120)

    events = detect_events(telemetry)
    speeds = [r["speed_kmh"] for r in telemetry]

    score_result = calculate_score(
        total_readings=len(telemetry),
        hard_brake_count=events["hard_brake_count"],
        aggressive_accel_count=events["aggressive_accel_count"],
        overspeed_count=events["overspeed_count"],
        speed_values=speeds,
    )

    fuel_result = calculate_fuel_efficiency(telemetry)

    # Build a report dict manually (same structure as engine.py)
    report = {
        "trip_id":            "TEST-001",
        "trip_start":         str(telemetry[0]["timestamp"]),
        "trip_end":           str(telemetry[-1]["timestamp"]),
        "duration":           f"{len(telemetry)//60}m {len(telemetry)%60}s",
        "duration_seconds":   len(telemetry),
        "avg_speed_kmh":      round(float(np.mean(speeds)), 2),
        "max_speed_kmh":      round(float(np.max(speeds)), 2),
        "hard_brake_count":        events["hard_brake_count"],
        "aggressive_accel_count":  events["aggressive_accel_count"],
        "overspeed_count":         events["overspeed_count"],
        "hard_brakes":             events["hard_brakes"],
        "aggressive_accels":       events["aggressive_accels"],
        "overspeed_events":        events["overspeed_events"],
        "driving_score":      score_result["overall_score"],
        "grade":              score_result["grade"],
        "braking_score":      score_result["braking_score"],
        "acceleration_score": score_result["acceleration_score"],
        "overspeed_score":    score_result["overspeed_score"],
        "smoothness_score":   score_result["smoothness_score"],
        "fuel_used_percent":  fuel_result["fuel_used_percent"],
        "distance_km":        fuel_result["distance_km"],
        "fuel_efficiency_score": fuel_result["efficiency_score"],
    }

    print_report(report)
    print(f"✅ Day 3 test passed! Profile='{profile}', Readings={len(telemetry)}")
