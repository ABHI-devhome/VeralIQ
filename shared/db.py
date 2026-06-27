# One place to create the database connection.
# Every other file does: from shared.db import get_db

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    # Use this as a FastAPI dependency in routes
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close() 
