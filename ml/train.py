# train.py
# LSTM Autoencoder for detecting unusual patterns in telemetry sequences.
# An autoencoder learns "normal" patterns and flags anything it can't reconstruct.

import numpy as np


def build_sequences(telemetry: list[dict], window_size: int = 10) -> np.ndarray:
    """
    Convert flat telemetry list into overlapping sequences for LSTM.
    Each sequence = window_size consecutive readings.
    """
    features = np.array([
        [
            r["rpm"] / 6000,                    # normalize to 0-1
            r["engine_temp_celsius"] / 120,
            r["battery_voltage"] / 15,
            r["throttle_percent"] / 100,
            r["speed_kmh"] / 150,
        ]
        for r in telemetry
    ])

    sequences = []
    for i in range(len(features) - window_size):
        sequences.append(features[i:i + window_size])

    return np.array(sequences)


def run_lstm_anomaly(telemetry: list[dict], threshold: float = 0.02) -> dict:
    """
    Run LSTM Autoencoder on telemetry.
    Returns reconstruction errors and flags anomalous sequences.

    Note: For hackathon, we use a lightweight numpy-based approach
    that mimics LSTM behaviour without requiring TensorFlow to be installed.
    In production, replace with a real Keras LSTM model.
    """

    WINDOW_SIZE = 10

    if len(telemetry) < WINDOW_SIZE + 1:
        return {
            "lstm_anomaly_count": 0,
            "lstm_anomaly_ratio": 0.0,
            "mean_reconstruction_error": 0.0,
            "lstm_status": "INSUFFICIENT_DATA",
        }

    sequences = build_sequences(telemetry, WINDOW_SIZE)

    # ── Lightweight reconstruction error simulation ────────────────────────────
    # In a real LSTM autoencoder: encode → decode → measure error
    # Here: use rolling mean as "expected" and measure deviation
    reconstruction_errors = []
    for seq in sequences:
        expected = np.mean(seq, axis=0)          # "expected" = average of window
        errors   = np.mean((seq - expected) ** 2, axis=1)
        reconstruction_errors.append(float(np.mean(errors)))

    reconstruction_errors = np.array(reconstruction_errors)
    mean_error = float(np.mean(reconstruction_errors))
    std_error  = float(np.std(reconstruction_errors))

    # Flag sequences where error > mean + 2*std
    dynamic_threshold = mean_error + (2 * std_error)
    anomalous = reconstruction_errors > dynamic_threshold

    lstm_anomaly_count = int(np.sum(anomalous))
    lstm_anomaly_ratio = round(lstm_anomaly_count / len(sequences), 3)

    if lstm_anomaly_ratio > 0.2:
        lstm_status = "ABNORMAL_PATTERNS_DETECTED"
    elif lstm_anomaly_ratio > 0.1:
        lstm_status = "SOME_UNUSUAL_PATTERNS"
    else:
        lstm_status = "NORMAL"

    return {
        "lstm_anomaly_count":        lstm_anomaly_count,
        "lstm_anomaly_ratio":        lstm_anomaly_ratio,
        "mean_reconstruction_error": round(mean_error, 5),
        "lstm_status":               lstm_status,
    } 
