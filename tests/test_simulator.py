from simulator.profiles import PROFILES
from simulator.generator import generate_one_reading
from shared.constants import (
    HIGH_ENGINE_TEMP_CELSIUS,
    LOW_BATTERY_VOLTAGE,
)


def test_all_profiles_exist():
    required = ["normal", "aggressive", "highway", "faulty_battery", "overheating"]
    for name in required:
        assert name in PROFILES, f"Missing profile: {name}"


def test_reading_has_all_fields():
    profile = PROFILES["normal"]
    reading = generate_one_reading(profile, current_speed=50.0, fuel_level=80.0)
    required_fields = [
        "timestamp", "speed_kmh", "rpm", "throttle_percent",
        "brake_pressure", "engine_temp_celsius", "battery_voltage",
        "fuel_level_percent", "gear"
    ]
    for field in required_fields:
        assert field in reading, f"Missing field: {field}"


def test_speed_stays_in_range():
    profile = PROFILES["normal"]
    reading = generate_one_reading(profile, current_speed=50.0, fuel_level=80.0)
    assert abs(reading["speed_kmh"] - 50.0) <= 6


def test_faulty_battery_triggers_low_voltage():
    profile = PROFILES["faulty_battery"]
    voltages = [generate_one_reading(profile, 40.0, 70.0)["battery_voltage"] for _ in range(20)]
    assert any(v < LOW_BATTERY_VOLTAGE for v in voltages)


def test_overheating_profile_exceeds_temp():
    profile = PROFILES["overheating"]
    temps = [generate_one_reading(profile, 60.0, 70.0)["engine_temp_celsius"] for _ in range(20)]
    assert any(t > HIGH_ENGINE_TEMP_CELSIUS for t in temps)


def test_fuel_drains_over_time():
    profile = PROFILES["normal"]
    fuel = 80.0
    for _ in range(10):
        reading = generate_one_reading(profile, current_speed=50.0, fuel_level=fuel)
        assert reading["fuel_level_percent"] <= fuel
        fuel = reading["fuel_level_percent"] 
