# test_ml.py
# Run this to test Day 4 without needing PostgreSQL.
# Run with: python tests/test_ml.py aggressive

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import numpy as np
import random
from datetime import datetime, timedelta

from ml.anomaly import detect_anomalies
from ml.predictor import predict_maintenance, print_health_report
from ml.train import run_lstm_anomaly


def make_fake_telemetry(profile: str = "aggressive", seconds: int = 120) -> list[dict]:
    """Generate fake telemetry in memory for testing."""
    profiles = {
        "normal":         {"speed": (30, 70),  "rpm": (800, 2500),  "temp": (85, 95),   "battery": (12.4, 12.8), "fuel_drain": 0.002},
        "aggressive":     {"speed": (60, 120), "rpm": (3000, 5500), "temp": (95, 105),  "battery": (12.0, 12.5), "fuel_drain": 0.006},
        "faulty_battery": {"speed": (20, 60),  "rpm": (800, 2000),  "temp": (85, 92),   "battery": (10.5, 11.4), "fuel_drain": 0.002},
        "overheating":    {"speed": (40, 80),  "rpm": (3500, 5000), "temp": (102, 115), "battery": (12.0, 12.6), "fuel_drain": 0.005},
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
            "rpm":                 round(random.uniform(*p["rpm"]), 1),
            "throttle_percent":    round(random.uniform(10, 100), 1),
            "brake_pressure":      round(random.uniform(0, 80), 1),
            "engine_temp_celsius": round(random.uniform(*p["temp"]), 1),
            "battery_voltage":     round(random.uniform(*p["battery"]), 3),
            "fuel_level_percent":  round(fuel, 4),
            "gear":                random.randint(1, 6),
        })
    return telemetry


if __name__ == "__main__":
    profile = sys.argv[1] if len(sys.argv) > 1 else "overheating"
    print(f"\nTesting Day 4 with profile: {profile}")

    telemetry = make_fake_telemetry(profile=profile, seconds=120)

    # ── Step 1: Isolation Forest anomaly detection ─────────────────────────────
    anomaly_result = detect_anomalies(telemetry)
    print(f"\n[Isolation Forest]")
    print(f"  Anomalies found : {anomaly_result['anomaly_count']}")
    print(f"  Anomaly ratio   : {anomaly_result['anomaly_ratio'] * 100}%")

    # ── Step 2: LSTM Autoencoder ───────────────────────────────────────────────
    lstm_result = run_lstm_anomaly(telemetry)
    print(f"\n[LSTM Autoencoder]")
    print(f"  Status          : {lstm_result['lstm_status']}")
    print(f"  Anomalies found : {lstm_result['lstm_anomaly_count']}")
    print(f"  Recon Error     : {lstm_result['mean_reconstruction_error']}")

    # ── Step 3: Vehicle health prediction ─────────────────────────────────────
    health_report = predict_maintenance(telemetry, anomaly_result["anomaly_ratio"])
    print_health_report(health_report)

    print(f"✅ Day 4 test passed! Profile='{profile}', Readings={len(telemetry)}")
