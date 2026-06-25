"""
Auto Data Platform Configuration
"""
import os
from pathlib import Path

# Base paths
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
METADATA_DIR = DATA_DIR / "metadata"
LANCE_DIR = DATA_DIR / "lance"

# Lance Database Configuration
LANCE_DB_URI = os.getenv("LANCE_DB_URI", str(LANCE_DIR))

# PostgreSQL Configuration
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = int(os.getenv("POSTGRES_PORT", 5432))
POSTGRES_DB = os.getenv("POSTGRES_DB", "auto_data_platform")
POSTGRES_USER = os.getenv("POSTGRES_USER", "postgres")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "password")

POSTGRES_URI = f"postgresql://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"

# Kafka Configuration
KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
KAFKA_TOPIC_PREFIX = "ad."

# Ray Configuration
RAY_ADDRESS = os.getenv("RAY_ADDRESS", "auto")

# ClickHouse Configuration
CLICKHOUSE_HOST = os.getenv("CLICKHOUSE_HOST", "localhost")
CLICKHOUSE_PORT = int(os.getenv("CLICKHOUSE_PORT", 9000))

# Object Storage Configuration
S3_ENDPOINT = os.getenv("S3_ENDPOINT", "http://localhost:9000")
S3_ACCESS_KEY = os.getenv("S3_ACCESS_KEY", "minioadmin")
S3_SECRET_KEY = os.getenv("S3_SECRET_KEY", "minioadmin")
S3_BUCKET = os.getenv("S3_BUCKET", "ad-data-lake")

# API Configuration
API_HOST = os.getenv("API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("API_PORT", 8000))

# Lance Tables
LANCE_TABLES = {
    "clips": "clips.lance",
    "frames": "frames.lance",
    "sensor_frames": "sensor_frames.lance",
    "object_annotations": "object_annotations.lance",
    "scene_events": "scene_events.lance",
    "frame_image_embeddings": "frame_image_embeddings.lance",
    "clip_video_embeddings": "clip_video_embeddings.lance",
    "object_crop_embeddings": "object_crop_embeddings.lance",
    "trajectory_embeddings": "trajectory_embeddings.lance",
    "scene_text_embeddings": "scene_text_embeddings.lance",
    "dataset_samples": "dataset_samples.lance",
    "case_candidates": "case_candidates.lance",
    "case_similarity_edges": "case_similarity_edges.lance",
}

# Kafka Topics
KAFKA_TOPICS = {
    "raw_clip_uploaded": "ad.raw_clip_uploaded",
    "clip_normalized": "ad.clip_normalized",
    "quality_checked": "ad.quality_checked",
    "embedding_requested": "ad.embedding_requested",
    "embedding_generated": "ad.embedding_generated",
    "caption_generated": "ad.caption_generated",
    "index_build_requested": "ad.index_build_requested",
    "index_built": "ad.index_built",
    "case_created": "ad.case_created",
    "dataset_version_created": "ad.dataset_version_created",
    "dataset_version_released": "ad.dataset_version_released",
    "model_evaluation_completed": "ad.model_evaluation_completed",
}