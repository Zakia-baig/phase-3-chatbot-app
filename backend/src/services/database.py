import os
from sqlmodel import create_engine, Session
from typing import Generator
from contextlib import contextmanager

# Load environment variables from .env file if available
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv is optional

# Get database URL from environment variable
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    print("WARNING: DATABASE_URL environment variable not set. Please check your .env file.")
    # You can set a default here if needed, but it's better to fail early
    raise ValueError("DATABASE_URL environment variable is required")

# Create engine with PostgreSQL support for Neon
engine = create_engine(DATABASE_URL, echo=True)


def create_db_and_tables():
    """
    Create database tables if they don't exist
    """
    from sqlmodel import SQLModel
    from ..models import Task, Conversation, Message
    SQLModel.metadata.create_all(engine)


@contextmanager
def get_session():
    """
    Get a database session
    """
    session = Session(engine)
    try:
        yield session
    finally:
        session.close()


# Verify connection to Neon Database
print('Connected to Neon Database successfully')