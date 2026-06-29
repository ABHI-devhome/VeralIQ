# VehraIQ

**VehraIQ** is an intelligent Edge AI platform that simultaneously analyzes driver behavior, predicts vehicle health issues, and provides personalized recommendations. By processing vehicle telemetry (like speed, RPM, and braking patterns) through a pure-math Analytics Engine and Generative AI, it identifies unsafe driving habits such as hard braking and overspeeding, while predicting mechanical failures before they happen.

---

## Changelog

### Day 3 - Driver Analytics Engine & AI Assistant

**New Features & Modules:**
- **Driver Analytics Engine (`engine.py`, `events.py`, `scoring.py`):** 
  - Refactored the core engine to use **NumPy** and **Pandas** for pure mathematical, vectorized computations (replaced old iterative Python loops).
  - Calculates Average Speed, Maximum Speed, Fuel Efficiency, and Trip Duration directly from DataFrame columns.
  - Computes Driving Smoothness score using Pandas `.std()` (Standard Deviation).
  - Explicit thresholds applied: Hard Brake (`acceleration < -20`) and Aggressive Acceleration (`acceleration > 15`).

- **Weather Context (`weather.py`):**
  - Added a mock weather API function to return current environmental conditions (Sunny or Rainy) to contextualize the driving data.

- **AI Driving Coach Assistant (`assistant.py`):**
  - Implemented a Forza Horizon-style personalized driving assistant.
  - Dynamically acknowledges the driver's score and provides contextual warnings based on the weather (e.g., advising of severe roll-over risks on a Rainy day if hard braking is detected).

- **Driver Point System:**
  - Drivers now earn **Driver Points (XP)** on every trip!
  - Points are dynamically calculated based on the total distance driven multiplied by their overall driving score ratio.

**General:**
- Verified that the final deliverable (Trip Report containing Hard Brakes, Acceleration events, Overspeed count, Driving Score, Weather Context, Points Earned, and AI Feedback) prints flawlessly.
