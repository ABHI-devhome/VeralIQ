# scoring.py
# Calculates an overall driving score out of 100.
# Each bad event deducts points from a component score.
# Final score = weighted average of all components.

import pandas as pd
from shared.constants import (
    SCORE_WEIGHT_BRAKING,
    SCORE_WEIGHT_ACCELERATION,
    SCORE_WEIGHT_OVERSPEED,
    SCORE_WEIGHT_SMOOTHNESS,
)


def calculate_score(
    total_readings: int,
    hard_brake_count: int,
    aggressive_accel_count: int,
    overspeed_count: int,
    speed_values: pd.Series,
) -> dict:
    """
    Calculate a driving score from 0 to 100 using Pandas/NumPy.

    Parameters:
        total_readings      : total number of telemetry rows (= trip duration in seconds)
        hard_brake_count    : from events.py
        aggressive_accel_count : from events.py
        overspeed_count     : from events.py
        speed_values        : pandas Series of speed_kmh values (for smoothness calculation)

    Returns dict with component scores and overall score.
    """

    if total_readings == 0:
        return {
            "braking_score": 0,
            "acceleration_score": 0,
            "overspeed_score": 0,
            "smoothness_score": 0,
            "overall_score": 0, 
            "grade": "N/A"
        }

    # ── Braking Score (100 = no hard brakes) ──────────────────────────────────
    # Each hard brake deducts 5 points, minimum 0
    braking_score = max(0, 100 - (hard_brake_count * 5))

    # ── Acceleration Score ─────────────────────────────────────────────────────
    accel_score = max(0, 100 - (aggressive_accel_count * 5))

    # ── Overspeed Score ────────────────────────────────────────────────────────
    # Penalise based on % of time spent overspeeding
    overspeed_ratio = overspeed_count / total_readings
    overspeed_score = max(0, 100 - (overspeed_ratio * 200))  # 50% time over = 0 score

    # ── Smoothness Score (based on speed variance) ────────────────────────────
    # Low variance = smooth driving = good score
    if len(speed_values) > 1:
        speed_std = speed_values.std()
        # std dev of 0 = perfectly smooth (100), std dev of 30+ = erratic (0)
        smoothness_score = max(0, 100 - (speed_std * 2))
    else:
        smoothness_score = 100

    # ── Weighted Final Score ───────────────────────────────────────────────────
    overall = (
        braking_score      * SCORE_WEIGHT_BRAKING +
        accel_score        * SCORE_WEIGHT_ACCELERATION +
        overspeed_score    * SCORE_WEIGHT_OVERSPEED +
        smoothness_score   * SCORE_WEIGHT_SMOOTHNESS
    )
    overall = round(float(overall), 1)

    # ── Grade ──────────────────────────────────────────────────────────────────
    if overall >= 90:
        grade = "A"
    elif overall >= 75:
        grade = "B"
    elif overall >= 60:
        grade = "C"
    elif overall >= 45:
        grade = "D"
    else:
        grade = "F"

    return {
        "braking_score":      round(float(braking_score), 1),
        "acceleration_score": round(float(accel_score), 1),
        "overspeed_score":    round(float(overspeed_score), 1),
        "smoothness_score":   round(float(smoothness_score), 1),
        "overall_score":      overall,
        "grade":              grade,
    }
