"""
Ray Compute Service - Distributed AI task execution
"""
import uuid
from datetime import datetime
from typing import Dict, List, Optional
import ray

from ..config import *
from ..services import FeatureService, create_feature_service


@ray.remote
class EmbeddingWorker:
    """Ray actor for embedding generation"""
    
    def __init__(self, lance_db_uri: str, postgres_uri: str):
        self.feature_service = create_feature_service(lance_db_uri, postgres_uri)
    
    def generate_frame_embedding(self, frame_id: str, image_uri: str) -> str:
        """Generate embedding for a frame"""
        return self.feature_service.generate_frame_image_embeddings(frame_id, image_uri)
    
    def generate_clip_embedding(self, clip_id: str, video_uri: str) -> str:
        """Generate embedding for a clip"""
        return self.feature_service.generate_clip_video_embeddings(clip_id, video_uri)


@ray.remote
class CaptionWorker:
    """Ray actor for caption generation"""
    
    def __init__(self, lance_db_uri: str, postgres_uri: str):
        self.feature_service = create_feature_service(lance_db_uri, postgres_uri)
    
    def generate_caption(self, frame_id: str, image_uri: str) -> str:
        """Generate caption for a frame"""
        return self.feature_service.generate_caption(frame_id, image_uri)


@ray.remote
class QualityScoreWorker:
    """Ray actor for quality score calculation"""
    
    def __init__(self, lance_db_uri: str, postgres_uri: str):
        self.feature_service = create_feature_service(lance_db_uri, postgres_uri)
    
    def calculate_quality_score(self, sample_type: str, sample_id: str) -> float:
        """Calculate quality score"""
        return self.feature_service.calculate_quality_score(sample_type, sample_id)


class RayComputeService:
    """Service for managing Ray compute tasks"""
    
    def __init__(self, lance_db_uri: str, postgres_uri: str, ray_address: str = "auto"):
        # Initialize Ray
        if not ray.is_initialized():
            ray.init(address=ray_address, ignore_reinit_error=True)
        
        self.lance_db_uri = lance_db_uri
        self.postgres_uri = postgres_uri
        
        # Create workers
        self.embedding_workers = [
            EmbeddingWorker.remote(lance_db_uri, postgres_uri)
            for _ in range(4)  # Create 4 workers
        ]
        
        self.caption_workers = [
            CaptionWorker.remote(lance_db_uri, postgres_uri)
            for _ in range(2)  # Create 2 workers
        ]
        
        self.quality_workers = [
            QualityScoreWorker.remote(lance_db_uri, postgres_uri)
            for _ in range(2)  # Create 2 workers
        ]
    
    def batch_generate_embeddings(
        self,
        frame_ids: List[str],
        image_uris: List[str]
    ) -> List[str]:
        """
        Batch generate embeddings using Ray
        
        Args:
            frame_ids: List of frame IDs
            image_uris: List of image URIs
        
        Returns:
            embedding_ids: List of generated embedding IDs
        """
        # Distribute tasks across workers
        tasks = []
        for i, (frame_id, image_uri) in enumerate(zip(frame_ids, image_uris)):
            worker = self.embedding_workers[i % len(self.embedding_workers)]
            task = worker.generate_frame_embedding.remote(frame_id, image_uri)
            tasks.append(task)
        
        # Wait for all tasks to complete
        embedding_ids = ray.get(tasks)
        
        return embedding_ids
    
    def batch_generate_captions(
        self,
        frame_ids: List[str],
        image_uris: List[str]
    ) -> List[str]:
        """
        Batch generate captions using Ray
        
        Args:
            frame_ids: List of frame IDs
            image_uris: List of image URIs
        
        Returns:
            captions: List of generated captions
        """
        # Distribute tasks across workers
        tasks = []
        for i, (frame_id, image_uri) in enumerate(zip(frame_ids, image_uris)):
            worker = self.caption_workers[i % len(self.caption_workers)]
            task = worker.generate_caption.remote(frame_id, image_uri)
            tasks.append(task)
        
        # Wait for all tasks to complete
        captions = ray.get(tasks)
        
        return captions
    
    def batch_calculate_quality_scores(
        self,
        sample_ids: List[str],
        sample_type: str
    ) -> List[float]:
        """
        Batch calculate quality scores using Ray
        
        Args:
            sample_ids: List of sample IDs
            sample_type: Sample type
        
        Returns:
            quality_scores: List of quality scores
        """
        # Distribute tasks across workers
        tasks = []
        for i, sample_id in enumerate(sample_ids):
            worker = self.quality_workers[i % len(self.quality_workers)]
            task = worker.calculate_quality_score.remote(sample_type, sample_id)
            tasks.append(task)
        
        # Wait for all tasks to complete
        quality_scores = ray.get(tasks)
        
        return quality_scores
    
    def get_cluster_status(self) -> Dict:
        """Get Ray cluster status"""
        return {
            "nodes": len(ray.nodes()),
            "actors": len(ray.list_named_actors()),
            "resources": ray.available_resources(),
            "initialized": ray.is_initialized()
        }


def create_ray_compute_service(
    lance_db_uri: str = None,
    postgres_uri: str = None,
    ray_address: str = None
) -> RayComputeService:
    """Create Ray compute service instance"""
    lance_db_uri = lance_db_uri or LANCE_DB_URI
    postgres_uri = postgres_uri or POSTGRES_URI
    ray_address = ray_address or RAY_ADDRESS
    return RayComputeService(lance_db_uri, postgres_uri, ray_address)