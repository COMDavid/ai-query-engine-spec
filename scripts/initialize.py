"""
Initialize Auto Data Platform
"""
import os
from pathlib import Path

from src.config import *
from src.models import initialize_lance_database, init_database


def initialize_platform():
    """Initialize the entire platform"""
    print("Initializing Auto Data Platform...")
    
    # Create necessary directories
    Path(LANCE_DIR).mkdir(parents=True, exist_ok=True)
    Path(DATA_DIR).mkdir(parents=True, exist_ok=True)
    Path(RAW_DATA_DIR).mkdir(parents=True, exist_ok=True)
    Path(METADATA_DIR).mkdir(parents=True, exist_ok=True)
    
    print("Created directories")
    
    # Initialize Lance database
    print("Initializing Lance database...")
    lance_manager = initialize_lance_database(LANCE_DB_URI)
    print("Lance database initialized")
    
    # Initialize PostgreSQL database
    print("Initializing PostgreSQL database...")
    engine, session = init_database(POSTGRES_URI)
    print("PostgreSQL database initialized")
    
    print("\nPlatform initialization complete!")
    print(f"Lance DB URI: {LANCE_DB_URI}")
    print(f"PostgreSQL URI: {POSTGRES_URI}")
    
    return lance_manager, session


if __name__ == "__main__":
    initialize_platform()