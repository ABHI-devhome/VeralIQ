# profiles.py
# Defines different driving styles.
# generator.py will import these to decide how the car behaves.

PROFILES = {
    "normal": {
        "speed_range": (30, 70),           # km/h — typical city driving
        "rpm_range": (800, 2500),
        "throttle_range": (10, 50),        # percent
        "brake_range": (0, 20),
        "engine_temp_range": (85, 95),     # celsius — normal operating temp
        "battery_voltage_range": (12.4, 12.8),
        "fuel_drain_per_second": 0.002,    # percent per second
        "gear_range": (2, 4),
    },

    "aggressive": {
        "speed_range": (60, 120),          # overspeeding likely
        "rpm_range": (3000, 5500),         # high revving
        "throttle_range": (50, 100),       # heavy throttle
        "brake_range": (30, 80),           # hard braking
        "engine_temp_range": (95, 105),    # engine getting hot
        "battery_voltage_range": (12.0, 12.5),
        "fuel_drain_per_second": 0.006,    # burns more fuel
        "gear_range": (3, 6),
    },

    "highway": {
        "speed_range": (80, 110),          # constant highway speed
        "rpm_range": (2000, 3000),
        "throttle_range": (30, 55),
        "brake_range": (0, 10),            # rarely brakes on highway
        "engine_temp_range": (88, 96),
        "battery_voltage_range": (12.5, 12.9),
        "fuel_drain_per_second": 0.003,
        "gear_range": (5, 6),
    },

    "faulty_battery": {
        "speed_range": (20, 60),
        "rpm_range": (800, 2000),
        "throttle_range": (10, 40),
        "brake_range": (0, 15),
        "engine_temp_range": (85, 92),
        "battery_voltage_range": (10.5, 11.4),  # LOW voltage — triggers alert
        "fuel_drain_per_second": 0.002,
        "gear_range": (1, 3),
    },

    "overheating": {
        "speed_range": (40, 80),
        "rpm_range": (3500, 5000),
        "throttle_range": (60, 90),
        "brake_range": (10, 40),
        "engine_temp_range": (102, 115),   # ABOVE 100 — triggers alert
        "battery_voltage_range": (12.0, 12.6),
        "fuel_drain_per_second": 0.005,
        "gear_range": (2, 4),
    },
}
