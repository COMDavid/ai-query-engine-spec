"""
Feature Service - Embedding generation and feature extraction
"""
import uuid
from datetime import datetime
from typing import Dict, List, Optional
import numpy as np
import pyarrow as pa

from ..config import *
from ..models import LanceTableManager, get_session, OutboxEvent


class FeatureService:
    """Service for generating embeddings and features"""
    
    def __init__(self, lance_db_uri: str, postgres_uri: str):
        self.lance_manager = LanceTableManager(lance_db_uri)
        self.db_session = get_session(postgres_uri)
    
    def generate_frame_image_embeddings(
        self,
        frame_id: str,
        image_uri: str,
        model_name: str = "clip",
        model_version: str = "v1.0"
    ) -> str:
        """
        Generate image embedding for a frame
        
        Args:
            frame_id: Frame ID
            image_uri: Image URI
            model_name: Model name
            model_version: Model version
        
        Returns:
            embedding_id: ID of generated embedding
        """
        # Generate embedding (simplified - in production use actual model)
        embedding_vector = self._generate_mock_embedding(512)
        
        # Create embedding record
        embedding_id = str(uuid.uuid4())
        
        # Get frame metadata
        frame_table = self.lance_manager.get_table("frames")
        frame_data = frame_table.search().where(f"frame_id = '{frame_id}'").limit(1).to_pandas()
        
        if len(frame_data) == 0:
            raise ValueError(f"Frame not found: {frame_id}")
        
        frame = frame_data.iloc[0]
        
        # Get clip metadata
        clip_table = self.lance_manager.get_table("clips")
        clip_data = clip_table.search().where(f"clip_id = '{frame['clip_id']}'").limit(1).to_pandas()
        
        clip = clip_data.iloc[0] if len(clip_data) > 0 else {}
        
        # Create embedding data
        embedding_data = {
            "embedding_id": embedding_id,
            "target_type": "frame",
            "target_id": frame_id,
            "frame_id": frame_id,
            "clip_id": frame["clip_id"],
            "sensor_name": "CAM_FRONT",
            "timestamp_ns": frame["timestamp_ns"],
            "image_uri": image_uri,
            "thumbnail_uri": "",
            "city": clip.get("city", "unknown"),
            "weather": clip.get("weather", "clear"),
            "time_of_day": clip.get("time_of_day", "day"),
            "road_type": clip.get("road_type", "urban"),
            "tags": clip.get("tags", []),
            "model_name": model_name,
            "model_version": model_version,
            "vector": embedding_vector,
            "caption": "",
            "objects_summary": "",
            "quality_score": frame.get("quality_score", 0.0),
            "scene_value_score": 0.0,
        }
        
        # Insert into Lance
        embedding_table = pa.table([embedding_data], schema=self.lance_manager.schemas.frame_image_embeddings_schema())
        self.lance_manager.insert_data("frame_image_embeddings", embedding_table)
        
        # Publish event
        self._publish_event("embedding_generated", embedding_id, {
            "embedding_id": embedding_id,
            "frame_id": frame_id,
            "model_name": model_name,
            "model_version": model_version
        })
        
        return embedding_id
    
    def generate_clip_video_embeddings(
        self,
        clip_id: str,
        video_uri: str,
        model_name: str = "video_clip",
        model_version: str = "v1.0"
    ) -> str:
        """
        Generate video embedding for a clip
        
        Args:
            clip_id: Clip ID
            video_uri: Video URI
            model_name: Model name
            model_version: Model version
        
        Returns:
            embedding_id: ID of generated embedding
        """
        # Generate embedding (simplified)
        embedding_vector = self._generate_mock_embedding(768)
        
        # Create embedding record
        embedding_id = str(uuid.uuid4())
        
        # Get clip metadata
        clip_table = self.lance_manager.get_table("clips")
        clip_data = clip_table.search().where(f"clip_id = '{clip_id}'").limit(1).to_pandas()
        
        if len(clip_data) == 0:
            raise ValueError(f"Clip not found: {clip_id}")
        
        clip = clip_data.iloc[0]
        
        # Create embedding data
        embedding_data = {
            "embedding_id": embedding_id,
            "clip_id": clip_id,
            "start_ts_ns": int(clip["start_ts"].timestamp() * 1e9),
            "end_ts_ns": int(clip["end_ts"].timestamp() * 1e9),
            "video_preview_uri": video_uri,
            "key_frame_uris": [],
            "model_name": model_name,
            "model_version": model_version,
            "vector": embedding_vector,
            "scene_caption": "",
            "tags": clip.get("tags", []),
            "quality_score": clip.get("quality_score", 0.0),
            "scene_value_score": 0.0,
        }
        
        # Insert into Lance
        embedding_table = pa.table([embedding_data], schema=self.lance_manager.schemas.clip_video_embeddings_schema())
        self.lance_manager.insert_data("clip_video_embeddings", embedding_table)
        
        # Publish event
        self._publish_event("embedding_generated", embedding_id, {
            "embedding_id": embedding_id,
            "clip_id": clip_id,
            "model_name": model_name,
            "model_version": model_version
        })
        
        return embedding_id
    
    def generate_trajectory_embeddings(
        self,
        trajectory_id: str,
        trajectory_points_uri: str,
        target_type: str = "ego",
        target_id: str = "",
        clip_id: str = "",
        model_name: str = "trajectory_encoder",
        model_version: str = "v1.0"
    ) -> str:
        """
        Generate trajectory embedding
        
        Args:
            trajectory_id: Trajectory ID
            trajectory_points_uri: Trajectory points URI
            target_type: Target type (ego, object)
            target_id: Target ID
            clip_id: Clip ID
            model_name: Model name
            model_version: Model version
        
        Returns:
            embedding_id: ID of generated embedding
        """
        # Generate embedding
        embedding_vector = self._generate_mock_embedding(256)
        
        # Create embedding data
        embedding_data = {
            "trajectory_id": trajectory_id,
            "target_type": target_type,
            "target_id": target_id,
            "clip_id": clip_id,
            "category": "",
            "start_ts_ns": 0,
            "end_ts_ns": 0,
            "trajectory_points_uri": trajectory_points_uri,
            "trajectory_summary": "",
            "behavior_tags": [],
            "vector": embedding_vector,
        }
        
        # Insert into Lance
        embedding_table = pa.table([embedding_data], schema=self.lance_manager.schemas.trajectory_embeddings_schema())
        self.lance_manager.insert_data("trajectory_embeddings", embedding_table)
        
        return trajectory_id
    
    def generate_caption(
        self,
        frame_id: str,
        image_uri: str,
        model_name: str = "vlm",
        model_version: str = "v1.0"
    ) -> str:
        """
        Generate caption for a frame using VLM
        
        Args:
            frame_id: Frame ID
            image_uri: Image URI
            model_name: Model name
            model_version: Model version
        
        Returns:
            caption: Generated caption
        """
        # Generate caption (simplified)
        caption = "A driving scene with multiple vehicles on an urban road during daytime."
        
        # Update embedding with caption
        # In production, would update the existing embedding record
        
        # Publish event
        self._publish_event("caption_generated", frame_id, {
            "frame_id": frame_id,
            "caption": caption,
            "model_name": model_name,
            "model_version": model_version
        })
        
        return caption
    
    def calculate_quality_score(
        self,
        sample_type: str,
        sample_id: str
    ) -> float:
        """
        Calculate quality score for a sample
        
        Args:
            sample_type: Sample type (clip, frame, object)
            sample_id: Sample ID
        
        Returns:
            quality_score: Quality score (0-1)
        """
        # Calculate quality score (simplified)
        # In production, would use actual quality metrics
        quality_score = np.random.uniform(0.5, 1.0)
        
        return float(quality_score)
    
    def batch_generate_embeddings(
        self,
        sample_ids: List[str],
        sample_type: str,
        model_name: str = "clip",
        model_version: str = "v1.0"
    ) -> List[str]:
        """
        Batch generate embeddings
        
        Args:
            sample_ids: List of sample IDs
            sample_type: Sample type
            model_name: Model name
            model_version: Model version
        
        Returns:
            embedding_ids: List of generated embedding IDs
        """
        embedding_ids = []
        
        for sample_id in sample_ids[:100]:  # Limit for demo
            if sample_type == "frame":
                embedding_id = self.generate_frame_image_embeddings(
                    sample_id,
                    "",
                    model_name,
                    model_version
                )
                embedding_ids.append(embedding_id)
        
        return embedding_ids
    
    def _generate_mock_embedding(self, dimension: int) -> List[float]:
        """Generate mock embedding vector"""
        # In production, use actual model inference
        return list(np.random.randn(dimension))
    
    def _publish_event(self, event_type: str, aggregate_id: str, payload: Dict):
        """Publish event to outbox"""
        event_id = str(uuid.uuid4())
        outbox_event = OutboxEvent(
            event_id=event_id,
            event_type=event_type,
            aggregate_type="embedding",
            aggregate_id=aggregate_id,
            payload=payload,
            status="pending"
        )
        self.db_session.add(outbox_event)
        self.db_session.commit()


def create_feature_service(lance_db_uri: str = None, postgres_uri: str = None) -> FeatureService:
    """Create feature service instance"""
    lance_db_uri = lance_db_uri or LANCE_DB_URI
    postgres_uri = postgres_uri or POSTGRES_URI
    return FeatureService(lance_db_uri, postgres_uri)