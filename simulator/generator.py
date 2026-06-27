# generator.py
# Generates one TelemetryPoint per second based on a driving profile.
# Saves each reading directly to PostgreSQL via SQLAlchemy.

import time
import random
import numpy as np
from datetime import datetime

from shared.schemas import TelemetryPoint
from shared.models import TelemetryLog
from shared.db import SessionLocal
from shared.constants import TELEMETRY_INTERVAL_SECONDS
from simulator.profiles import PROFILES


def generate_one_reading(profile: dict, current_speed: float, fuel_level: float) -> dict:
    """
    Generate a single telemetry reading.
    current_speed and fuel_level are passed in so they change smoothly
    (speed doesn't jump from 30 to 90 instantly).
    """

    p = profile

    # Speed changes gradually — max 5 km/h change per second
    target_speed = random.uniform(*p["speed_range"])
    new_speed = current_speed + np.clip(target_speed - current_speed, -5, 5)
    new_speed = round(max(0, new_speed), 2)

    # RPM roughly follows speed
    rpm_base = random.uniform(*p["rpm_range"])
    rpm = round(rpm_base + (new_speed * 10), 2)

    throttle = round(random.uniform(*p["throttle_range"]), 2)
    brake = round(random.uniform(*p["brake_range"]), 2)
    engine_temp = round(random.uniform(*p["engine_temp_range"]), 2)
    battery_voltage = round(random.uniform(*p["battery_voltage_range"]), 4)

    # Fuel drains slowly
    new_fuel = round(max(0, fuel_level - p["fuel_drain_per_second"]), 4)

    gear = random.randint(*p["gear_range"])

    return {
        "timestamp": datetime.utcnow(),
        "speed_kmh": new_speed,
        "rpm": rpm,
        "throttle_percent": throttle,
        "brake_pressure": brake,
        "engine_temp_celsius": engine_temp,
        "battery_voltage": battery_voltage,
        "fuel_level_percent": new_fuel,
        "gear": gear,
    }


def save_to_db(trip_id: str, reading: dict):
    """Save one telemetry reading to PostgreSQL."""
    db = SessionLocal()
    try:
        log = TelemetryLog(
            trip_id=trip_id,
            timestamp=reading["timestamp"],
            speed_kmh=reading["speed_kmh"],
            rpm=reading["rpm"],
            throttle_percent=reading["throttle_percent"],
            brake_pressure=reading["brake_pressure"],
            engine_temp_celsius=reading["engine_temp_celsius"],
            battery_voltage=reading["battery_voltage"],
            fuel_level_percent=reading["fuel_level_percent"],
            gear=reading["gear"],
        )
        db.add(log)
        db.commit()
    finally:
        db.close()


def run_simulation(trip_id: str, profile_name: str = "normal", duration_seconds: int = 60):
    """
    Run the simulator for a given number of seconds.
    Prints each reading to terminal AND saves to DB.
    
    trip_id       — unique ID for this trip (from the Trip table)
    profile_name  — one of: normal, aggressive, highway, faulty_battery, overheating
    duration_seconds — how long to simulate
    """

    if profile_name not in PROFILES:
        raise ValueError(f"Unknown profile '{profile_name}'. Choose from: {list(PROFILES.keys())}")

    profile = PROFILES[profile_name]
    print(f"\n--- Starting simulation ---")
    print(f"Trip ID   : {trip_id}")
    print(f"Profile   : {profile_name}")
    print(f"Duration  : {duration_seconds} seconds")
    print(f"-" * 40)

    current_speed = float(random.uniform(*profile["speed_range"]))
    fuel_level = 80.0  # start at 80% fuel

    for i in range(duration_seconds):
        reading = generate_one_reading(profile, current_speed, fuel_level)
        current_speed = reading["speed_kmh"]
        fuel_level = reading["fuel_level_percent"]

        save_to_db(trip_id, reading)

        # Print nicely to terminal so you can watch it live
        print(
            f"[{i+1:03d}s] "
            f"Speed={reading['speed_kmh']:6.1f} km/h | "
            f"RPM={reading['rpm']:7.1f} | "
            f"Throttle={reading['throttle_percent']:5.1f}% | "
            f"Brake={reading['brake_pressure']:5.1f} | "
            f"Temp={reading['engine_temp_celsius']:5.1f}°C | "
            f"Batt={reading['battery_voltage']:.2f}V | "
            f"Fuel={reading['fuel_level_percent']:.2f}%"
        )

        time.sleep(TELEMETRY_INTERVAL_SECONDS)

    print(f"\n--- Simulation complete. {duration_seconds} rows saved to DB. ---\n")
