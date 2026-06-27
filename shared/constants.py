# All thresholds live here. Everyone imports from this file.
# If a number needs to change, change it ONLY here.

HARSH_BRAKE_THRESHOLD = -20        # m/s^2 — below this = hard brake
AGGRESSIVE_ACC_THRESHOLD = 15      # m/s^2 — above this = aggressive
OVERSPEED_THRESHOLD_KMH = 80       # km/h  — above this = overspeeding
HIGH_RPM_THRESHOLD = 4000          # RPM   — above this = engine stress
HIGH_ENGINE_TEMP_CELSIUS = 100     # °C    — above this = overheating
LOW_BATTERY_VOLTAGE = 11.5         # V     — below this = battery weak
FUEL_CRITICAL_PERCENT = 10         # %     — below this = very low fuel

TELEMETRY_INTERVAL_SECONDS = 1     # how often simulator sends data

DRIVING_SCORE_MAX = 100 
