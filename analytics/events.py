# events.py
# Detects driving events from a telemetry dataframe.
# Input  : pandas DataFrame
# Output : dict with counts and details of each event type

import pandas as pd
from shared.constants import (
    SPEED_LIMIT_KMPH,
)

def detect_events(df: pd.DataFrame) -> dict:
    """
    Calculate acceleration (change in speed per second) and flag events.
    Uses pure mathematics with NumPy and Pandas.

    Returns a dict with lists of events and their counts.
    """
    if df.empty:
        return {
            "hard_brakes": [],
            "aggressive_accels": [],
            "overspeed_events": [],
            "hard_brake_count": 0,
            "aggressive_accel_count": 0,
            "overspeed_count": 0,
        }

    df = df.copy()
    # ── Acceleration = change in speed per second ──────────────────────────
    df['acceleration'] = df['speed_kmh'].diff()

    # Thresholds: acceleration < -20 -> Hard Brake, acceleration > 15 -> Aggressive Acceleration
    hard_brakes_df = df[df['acceleration'] < -20]
    aggressive_accels_df = df[df['acceleration'] > 15]
    overspeed_events_df = df[df['speed_kmh'] > SPEED_LIMIT_KMPH]

    hard_brakes = hard_brakes_df[['timestamp', 'acceleration']].rename(columns={'acceleration': 'deceleration'}).to_dict('records')
    aggressive_accels = aggressive_accels_df[['timestamp', 'acceleration']].to_dict('records')
    overspeed_events = overspeed_events_df[['timestamp', 'speed_kmh']].to_dict('records')

    # Formatting decimals for report
    for event in hard_brakes:
        event['deceleration'] = round(float(event['deceleration']), 2)
    for event in aggressive_accels:
        event['acceleration'] = round(float(event['acceleration']), 2)
    for event in overspeed_events:
        event['speed_kmh'] = round(float(event['speed_kmh']), 2)

    return {
        "hard_brakes": hard_brakes,
        "aggressive_accels": aggressive_accels,
        "overspeed_events": overspeed_events,
        "hard_brake_count": len(hard_brakes),
        "aggressive_accel_count": len(aggressive_accels),
        "overspeed_count": len(overspeed_events),
    }
