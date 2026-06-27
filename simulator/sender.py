# sender.py
# Entry point to run the simulator.
# Creates a Trip in DB, then calls run_simulation().
# Run this file directly: python -m simulator.sender

import uuid
import argparse
from datetime import datetime

from shared.db import SessionLocal, engine
from shared.models import Base, Trip
from simulator.generator import run_simulation


def create_trip() -> str:
    """Insert a new Trip row in DB and return its ID."""
    db = SessionLocal()
    try:
        trip_id = str(uuid.uuid4())
        trip = Trip(id=trip_id, start_time=datetime.utcnow(), status="active")
        db.add(trip)
        db.commit()
        print(f"Trip created in DB: {trip_id}")
        return trip_id
    finally:
        db.close()


def end_trip(trip_id: str):
    """Mark the trip as completed."""
    db = SessionLocal()
    try:
        trip = db.query(Trip).filter(Trip.id == trip_id).first()
        if trip:
            trip.end_time = datetime.utcnow()
            trip.status = "completed"
            db.commit()
            print(f"Trip marked as completed: {trip_id}")
    finally:
        db.close()


if __name__ == "__main__":
    # Allow running with arguments:
    # python -m simulator.sender --profile aggressive --duration 120

    parser = argparse.ArgumentParser(description="VehraIQ Telemetry Simulator")
    parser.add_argument(
        "--profile",
        type=str,
        default="normal",
        choices=["normal", "aggressive", "highway", "faulty_battery", "overheating"],
        help="Driving profile to simulate"
    )
    parser.add_argument(
        "--duration",
        type=int,
        default=60,
        help="How many seconds to simulate (default: 60)"
    )
    args = parser.parse_args()

    # Make sure tables exist
    Base.metadata.create_all(bind=engine)

    # Create trip, simulate, close trip
    trip_id = create_trip()
    try:
        run_simulation(trip_id, args.profile, args.duration)
    finally:
        end_trip(trip_id) 
