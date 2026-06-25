"""
Test basic functionality of Auto Data Platform
"""
import pytest
import sys
sys.path.append('..')

from src.config import *
from src.models import LanceSchemas, LanceTableManager, initialize_lance_database
from src.services import create_search_service, create_dataset_service


def test_lance_schemas():
    """Test Lance schema definitions"""
    schemas = LanceSchemas()
    
    # Test clips schema
    clips_schema = schemas.clips_schema()
    assert clips_schema is not None
    assert "clip_id" in clips_schema.names
    
    # Test frames schema
    frames_schema = schemas.frames_schema()
    assert frames_schema is not None
    assert "frame_id" in frames_schema.names
    
    # Test sensor_frames schema
    sensor_frames_schema = schemas.sensor_frames_schema()
    assert sensor_frames_schema is not None
    assert "sensor_frame_id" in sensor_frames_schema.names
    
    print("All Lance schemas validated")


def test_lance_table_manager():
    """Test Lance table manager"""
    # Initialize Lance database
    manager = initialize_lance_database(LANCE_DB_URI)
    
    # Check tables exist
    table_names = manager.db.table_names()
    assert "clips" in table_names
    assert "frames" in table_names
    assert "sensor_frames" in table_names
    
    print("All Lance tables created")


def test_search_service():
    """Test search service"""
    search_service = create_search_service()
    
    # Test search clips (should return empty results initially)
    results = search_service.search_clips({}, "test_user", limit=10)
    assert results is not None
    
    print("Search service works")


def test_dataset_service():
    """Test dataset service"""
    dataset_service = create_dataset_service()
    
    # Test list datasets (should return empty list initially)
    datasets = dataset_service.list_dataset_versions()
    assert datasets is not None
    
    print("Dataset service works")


if __name__ == "__main__":
    test_lance_schemas()
    test_lance_table_manager()
    test_search_service()
    test_dataset_service()
    print("\nAll tests passed!")