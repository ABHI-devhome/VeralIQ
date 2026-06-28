# constants.py
# All thresholds and config values used across the project.
# Change values here — they update everywhere automatically.

# ─── Simulator ────────────────────────────────────────────────────────────────
TELEMETRY_INTERVAL_SECONDS = 1  # one reading per second

# ─── Speed Thresholds (km/h) ──────────────────────────────────────────────────
SPEED_LIMIT_KMPH = 80           # anything above this is "overspeed"

# ─── Acceleration Thresholds (km/h per second) ────────────────────────────────
HARD_BRAKE_THRESHOLD = -20      # deceleration sharper than -20 km/h/s
AGGRESSIVE_ACCEL_THRESHOLD = 15 # acceleration harder than +15 km/h/s

# ─── Driving Score Weights (must add up to 1.0) ───────────────────────────────
SCORE_WEIGHT_BRAKING = 0.30         # 30% of score
SCORE_WEIGHT_ACCELERATION = 0.25    # 25% of score
SCORE_WEIGHT_OVERSPEED = 0.25       # 25% of score
SCORE_WEIGHT_SMOOTHNESS = 0.20      # 20% of score

# ─── Fuel Efficiency ──────────────────────────────────────────────────────────
# Fuel burned per km at different speed bands (percent per km — rough estimate)
FUEL_EFFICIENCY_IDEAL_SPEED_MIN = 50  # km/h — sweet spot start
FUEL_EFFICIENCY_IDEAL_SPEED_MAX = 80  # km/h — sweet spot end

# ─── Vehicle Health Thresholds ────────────────────────────────────────────────
BATTERY_VOLTAGE_MIN = 11.5      # below this → battery alert
BATTERY_VOLTAGE_CRITICAL = 10.5 # below this → critical battery
ENGINE_TEMP_MAX = 100           # above this → overheating alert
ENGINE_TEMP_CRITICAL = 110      # above this → critical overheating
RPM_MAX_NORMAL = 4000           # above this → engine stress