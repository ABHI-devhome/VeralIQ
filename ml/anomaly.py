# anomaly.py
# Uses Isolation Forest to detect anomalies in telemetry data.
# No historical data needed — works on a single trip.

import numpy as np
from sklearn.ensemble import IsolationForest


def detect_anomalies(telemetry: list[dict]) -> dict:
    """
    Run Isolation Forest on telemetry data to find anomalous readings.

    Input  : list of telemetry dicts (from simulator or DB)
    Output : dict with anomaly count, anomaly indices, and anomaly score
    """

    if len(telemetry) < 10:
        return {
            "anomaly_count": 0,
            "anomaly_indices": [],
            "anomaly_ratio": 0.0,
            "anomalous_readings": [],
        }

    # ── Features used for anomaly detection ───────────────────────────────────
    features = np.array([
        [
            r["rpm"],
            r["engine_temp_celsius"],
            r["battery_voltage"],
            r["throttle_percent"],
            r["brake_pressure"],
            r["speed_kmh"],
        ]
        for r in telemetry
    ])

    # ── Isolation Forest ───────────────────────────────────────────────────────
    # contamination = expected % of anomalies (10% is a safe default)
    model = IsolationForest(
        n_estimators=100,
        contamination=0.1,
        random_state=42
    )
    predictions = model.fit_predict(features)
    # -1 = anomaly, 1 = normal
    anomaly_indices = [i for i, p in enumerate(predictions) if p == -1]

    anomalous_readings = [
        {
            "index": i,
            "timestamp": str(telemetry[i]["timestamp"]),
            "rpm": telemetry[i]["rpm"],
            "engine_temp_celsius": telemetry[i]["engine_temp_celsius"],
            "battery_voltage": telemetry[i]["battery_voltage"],
            "speed_kmh": telemetry[i]["speed_kmh"],
        }
        for i in anomaly_indices
    ]

    return {
        "anomaly_count": len(anomaly_indices),
        "anomaly_indices": anomaly_indices,
        "anomaly_ratio": round(len(anomaly_indices) / len(telemetry), 3),
        "anomalous_readings": anomalous_readings,
    }
