# FastAPI app entry point.
# Person 4 owns this file.

from fastapi import FastAPI
from shared.db import engine
from shared.models import Base

# This line creates all tables in PostgreSQL on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(title="VehraIQ API", version="1.0.0")


@app.get("/")
def root():
    return {"status": "VehraIQ backend running"}


# Routes will be added here Day 5 onward
# from api.routes import trips, telemetry, feedback, health
# app.include_router(trips.router)
