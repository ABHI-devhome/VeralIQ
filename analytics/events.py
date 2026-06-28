# events.py
# Detects driving events from a list of telemetry readings.
# Input  : list of dicts (each dict = one telemetry row from DB)
# Output : dict with counts and details of each event type

from shared.constants import (
    HARD_BRAKE_THRESHOLD,
    AGGRESSIVE_ACCEL_THRESHOLD,
    SPEED_LIMIT_KMPH,
)


def detect_events(telemetry: list[dict]) -> dict:
    """
    Walk through the telemetry readings one by one.
    Compare each reading's speed to the previous one to calculate acceleration.
    Flag events when thresholds are crossed.

    Returns a dict:
    {
        "hard_brakes":        [ { "timestamp": ..., "deceleration": ... }, ... ],
        "aggressive_accels":  [ { "timestamp": ..., "acceleration":  ... }, ... ],
        "overspeed_events":   [ { "timestamp": ..., "speed_kmh":     ... }, ... ],
        "hard_brake_count":       int,
        "aggressive_accel_count": int,
        "overspeed_count":        int,
    }
    """

    hard_brakes = []
    aggressive_accels = []
    overspeed_events = []

    for i in range(1, len(telemetry)):
        prev = telemetry[i - 1]
        curr = telemetry[i]

        # ── Acceleration = change in speed per second ──────────────────────────
        # TELEMETRY_INTERVAL_SECONDS is 1, so delta speed = acceleration directly
        delta_speed = curr["speed_kmh"] - prev["speed_kmh"]

        # ── Hard Brake ─────────────────────────────────────────────────────────
        if delta_speed <= HARD_BRAKE_THRESHOLD:
            hard_brakes.append({
                "timestamp": curr["timestamp"],
                "deceleration": round(delta_speed, 2),
            })

        # ── Aggressive Acceleration ────────────────────────────────────────────
        elif delta_speed >= AGGRESSIVE_ACCEL_THRESHOLD:
            aggressive_accels.append({
                "timestamp": curr["timestamp"],
                "acceleration": round(delta_speed, 2),
            })

        # ── Overspeed ──────────────────────────────────────────────────────────
        if curr["speed_kmh"] > SPEED_LIMIT_KMPH:
            overspeed_events.append({
                "timestamp": curr["timestamp"],
                "speed_kmh": curr["speed_kmh"],
            })

    return {
        "hard_brakes": hard_brakes,
        "aggressive_accels": aggressive_accels,
        "overspeed_events": overspeed_events,
        "hard_brake_count": len(hard_brakes),
        "aggressive_accel_count": len(aggressive_accels),
        "overspeed_count": len(overspeed_events),
    }
