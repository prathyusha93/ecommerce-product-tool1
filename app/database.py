from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# SQLite DB file in project root (same folder where you run uvicorn)
DATABASE_URL = "sqlite:///./ecommerce.db"

# check_same_thread=False is required for SQLite when using uvicorn reload
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Single Base for the whole project (import this in models.py)
Base = declarative_base()
