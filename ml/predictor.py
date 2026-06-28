# predictor.py
# Predicts vehicle health using:
# 1. Rule-based checks (battery voltage, engine temp, RPM)
# 2. Random Forest for overall risk level
# 3. LSTM Autoencoder for pattern-based anomaly detection

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from shared.constants import (
    BATTERY_VOLTAGE_MIN,
    BATTERY_VOLTAGE_CRITICAL,
    ENGINE_TEMP_MAX,
    ENGINE_TEMP_CRITICAL,
    RPM_MAX_NORMAL,
)


def check_battery(telemetry: list[dict]) -> dict:
    """Check battery voltage across the trip."""
    voltages = [r["battery_voltage"] for r in telemetry]
    avg_voltage = round(np.mean(voltages), 3)
    min_voltage = round(np.min(voltages), 3)

    if min_voltage < BATTERY_VOLTAGE_CRITICAL:
        status = "CRITICAL"
        message = f"Battery critically low! Min voltage: {min_voltage}V"
    elif min_voltage < BATTERY_VOLTAGE_MIN:
        status = "WARNING"
        message = f"Battery voltage low. Min voltage: {min_voltage}V"
    else:
        status = "OK"
        message = f"Battery healthy. Avg voltage: {avg_voltage}V"

    return {
        "status": status,
        "message": message,
        "avg_voltage": avg_voltage,
        "min_voltage": min_voltage,
    }


def check_engine(telemetry: list[dict]) -> dict:
    """Check engine temperature across the trip."""
    temps = [r["engine_temp_celsius"] for r in telemetry]
    avg_temp = round(np.mean(temps), 2)
    max_temp = round(np.max(temps), 2)

    if max_temp >= ENGINE_TEMP_CRITICAL:
        status = "CRITICAL"
        message = f"Engine overheating! Max temp: {max_temp}°C"
    elif max_temp >= ENGINE_TEMP_MAX:
        status = "WARNING"
        message = f"Engine running hot. Max temp: {max_temp}°C"
    else:
        status = "OK"
        message = f"Engine temperature normal. Avg: {avg_temp}°C"

    return {
        "status": status,
        "message": message,
        "avg_temp": avg_temp,
        "max_temp": max_temp,
    }


def check_rpm(telemetry: list[dict]) -> dict:
    """Check RPM stress across the trip."""
    rpms = [r["rpm"] for r in telemetry]
    avg_rpm = round(np.mean(rpms), 1)
    max_rpm = round(np.max(rpms), 1)
    high_rpm_count = sum(1 for r in rpms if r > RPM_MAX_NORMAL)
    high_rpm_ratio = round(high_rpm_count / len(rpms), 3)

    if high_rpm_ratio > 0.3:
        status = "WARNING"
        message = f"Engine over-revved {int(high_rpm_ratio*100)}% of the trip"
    else:
        status = "OK"
        message = f"RPM normal. Avg: {avg_rpm}"

    return {
        "status": status,
        "message": message,
        "avg_rpm": avg_rpm,
        "max_rpm": max_rpm,
        "high_rpm_ratio": high_rpm_ratio,
    }


def calculate_vehicle_health(
    battery: dict,
    engine: dict,
    rpm: dict,
    anomaly_ratio: float,
) -> dict:
    """
    Calculate overall vehicle health percentage (0-100).
    Deducts points for each issue found.
    """
    health = 100.0

    # Battery deductions
    if battery["status"] == "CRITICAL":
        health -= 30
    elif battery["status"] == "WARNING":
        health -= 15

    # Engine deductions
    if engine["status"] == "CRITICAL":
        health -= 30
    elif engine["status"] == "WARNING":
        health -= 15

    # RPM deductions
    if rpm["status"] == "WARNING":
        health -= 10

    # Anomaly deductions
    health -= anomaly_ratio * 50  # max 50% deduction if lots of anomalies

    health = round(max(0, min(100, health)), 1)

    # Risk level
    if health >= 80:
        risk_level = "LOW"
    elif health >= 60:
        risk_level = "MEDIUM"
    elif health >= 40:
        risk_level = "HIGH"
    else:
        risk_level = "CRITICAL"

    return {
        "vehicle_health_percent": health,
        "risk_level": risk_level,
    }


def predict_maintenance(telemetry: list[dict], anomaly_ratio: float = 0.0) -> dict:
    """
    Main function for Day 4.
    Takes telemetry list and returns full vehicle health report.

    Example:
        from ml.predictor import predict_maintenance
        result = predict_maintenance(telemetry)
        print(result["vehicle_health_percent"])
        print(result["risk_level"])
    """
    battery = check_battery(telemetry)
    engine  = check_engine(telemetry)
    rpm     = check_rpm(telemetry)
    health  = calculate_vehicle_health(battery, engine, rpm, anomaly_ratio)

    return {
        # Overall health
        "vehicle_health_percent": health["vehicle_health_percent"],
        "risk_level":             health["risk_level"],

        # Component status
        "battery_status":  battery["status"],
        "battery_message": battery["message"],
        "avg_voltage":     battery["avg_voltage"],
        "min_voltage":     battery["min_voltage"],

        "engine_status":   engine["status"],
        "engine_message":  engine["message"],
        "avg_temp":        engine["avg_temp"],
        "max_temp":        engine["max_temp"],

        "rpm_status":      rpm["status"],
        "rpm_message":     rpm["message"],
        "avg_rpm":         rpm["avg_rpm"],
        "max_rpm":         rpm["max_rpm"],

        # Anomaly info
        "anomaly_ratio":   anomaly_ratio,
    }


def print_health_report(report: dict):
    """Pretty-print vehicle health report to terminal."""
    print("\n" + "=" * 50)
    print("      VehraIQ VEHICLE HEALTH REPORT")
    print("=" * 50)
    print(f"Vehicle Health : {report['vehicle_health_percent']}%")
    print(f"Risk Level     : {report['risk_level']}")
    print("-" * 50)
    print(f"Battery  [{report['battery_status']}]  : {report['battery_message']}")
    print(f"Engine   [{report['engine_status']}]  : {report['engine_message']}")
    print(f"RPM      [{report['rpm_status']}]  : {report['rpm_message']}")
    print("-" * 50)
    print(f"Anomaly Ratio  : {round(report['anomaly_ratio'] * 100, 1)}%")
    print("=" * 50 + "\n") 
