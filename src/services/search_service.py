"""
Search Service - Unified query interface
"""
import json
import uuid
from datetime import datetime
from typing import Dict, List, Optional, Any
import pandas as pd
import pyarrow as pa

from ..config import *
from ..models import LanceTableManager, get_session, AuditLog, PermissionPolicy


class SearchService:
    """Unified search service for multi-modal data"""
    
    def __init__(self, lance_db_uri: str, postgres_uri: str):
        self.lance_manager = LanceTableManager(lance_db_uri)
        self.db_session = get_session(postgres_uri)
    
    def search_clips(
        self,
        query: Dict[str, Any],
        user_id: str,
        limit: int = 100,
        offset: int = 0
    ) -> pd.DataFrame:
        """
        Search clips with structured query
        
        Args:
            query: Query DSL
            user_id: User ID for permission check
            limit: Result limit
            offset: Result offset
        
        Returns:
            DataFrame of clips
        """
        # Log search action
        self._log_audit(user_id, "search", "clip", "", query)
        
        # Build Lance query
        table = self.lance_manager.get_table("clips")
        
        # Apply filters
        filters = []
        if "city" in query:
            filters.append(f"city = '{query['city']}'")
        if "weather" in query:
            filters.append(f"weather = '{query['weather']}'")
        if "road_type" in query:
            filters.append(f"road_type = '{query['road_type}'")
        if "time_of_day" in query:
            filters.append(f"time_of_day = '{query['time_of_day']}'")
        if "quality_score_min" in query:
            filters.append(f"quality_score >= {query['quality_score_min']}")
        if "duration_min" in query:
            filters.append(f"duration_ms >= {query['duration_min']}")
        if "duration_max" in query:
            filters.append(f"duration_ms <= {query['duration_max']}")
        
        # Execute query
        if filters:
            filter_str = " AND ".join(filters)
            results = table.search().where(filter_str).limit(limit).to_pandas()
        else:
            results = table.to_pandas().head(limit)
        
        return results
    
    def search_frames(
        self,
        query: Dict[str, Any],
        user_id: str,
        limit: int = 100,
        offset: int = 0
    ) -> pd.DataFrame:
        """
        Search frames with structured query
        
        Args:
            query: Query DSL
            user_id: User ID for permission check
            limit: Result limit
            offset: Result offset
        
        Returns:
            DataFrame of frames
        """
        # Log search action
        self._log_audit(user_id, "search", "frame", "", query)
        
        # Build Lance query
        table = self.lance_manager.get_table("frames")
        
        # Apply filters
        filters = []
        if "clip_id" in query:
            filters.append(f"clip_id = '{query['clip_id']}'")
        if "has_camera" in query:
            filters.append(f"has_camera = {query['has_camera']}")
        if "has_lidar" in query:
            filters.append(f"has_lidar = {query['has_lidar']}")
        if "object_count_min" in query:
            filters.append(f"object_count >= {query['object_count_min']}")
        if "quality_score_min" in query:
            filters.append(f"quality_score >= {query['quality_score_min']}")
        
        # Execute query
        if filters:
            filter_str = " AND ".join(filters)
            results = table.search().where(filter_str).limit(limit).to_pandas()
        else:
            results = table.to_pandas().head(limit)
        
        return results
    
    def search_objects(
        self,
        query: Dict[str, Any],
        user_id: str,
        limit: int = 100,
        offset: int = 0
    ) -> pd.DataFrame:
        """
        Search object annotations
        
        Args:
            query: Query DSL
            user_id: User ID for permission check
            limit: Result limit
            offset: Result offset
        
        Returns:
            DataFrame of object annotations
        """
        # Log search action
        self._log_audit(user_id, "search", "object_annotation", "", query)
        
        # Build Lance query
        table = self.lance_manager.get_table("object_annotations")
        
        # Apply filters
        filters = []
        if "frame_id" in query:
            filters.append(f"frame_id = '{query['frame_id']}'")
        if "clip_id" in query:
            filters.append(f"clip_id = '{query['clip_id']}'")
        if "category_name" in query:
            filters.append(f"category_name = '{query['category_name']}'")
        if "canonical_category" in query:
            filters.append(f"canonical_category = '{query['canonical_category']}'")
        if "distance_to_ego_max" in query:
            filters.append(f"distance_to_ego <= {query['distance_to_ego_max']}")
        if "visibility_level" in query:
            filters.append(f"visibility_level = '{query['visibility_level']}'")
        
        # Execute query
        if filters:
            filter_str = " AND ".join(filters)
            results = table.search().where(filter_str).limit(limit).to_pandas()
        else:
            results = table.to_pandas().head(limit)
        
        return results
    
    def vector_search(
        self,
        query_vector: List[float],
        table_name: str,
        user_id: str,
        limit: int = 100,
        filters: Optional[Dict[str, Any]] = None
    ) -> pd.DataFrame:
        """
        Vector similarity search
        
        Args:
            query_vector: Query vector
            table_name: Lance table name
            user_id: User ID for permission check
            limit: Result limit
            filters: Additional filters
        
        Returns:
            DataFrame of results
        """
        # Log search action
        self._log_audit(user_id, "vector_search", table_name, "", {"limit": limit})
        
        # Get table
        table = self.lance_manager.get_table(table_name)
        
        # Execute vector search
        results = table.search(query_vector).limit(limit).to_pandas()
        
        # Apply additional filters if provided
        if filters and len(results) > 0:
            for key, value in filters.items():
                if key in results.columns:
                    results = results[results[key] == value]
        
        return results
    
    def hybrid_search(
        self,
        text_query: str,
        query_vector: List[float],
        table_name: str,
        user_id: str,
        limit: int = 100,
        filters: Optional[Dict[str, Any]] = None
    ) -> pd.DataFrame:
        """
        Hybrid search combining text and vector search
        
        Args:
            text_query: Text query for FTS
            query_vector: Query vector for vector search
            table_name: Lance table name
            user_id: User ID for permission check
            limit: Result limit
            filters: Additional filters
        
        Returns:
            DataFrame of results
        """
        # Log search action
        self._log_audit(user_id, "hybrid_search", table_name, "", {
            "text_query": text_query,
            "limit": limit
        })
        
        # Get table
        table = self.lance_manager.get_table(table_name)
        
        # Execute vector search
        vector_results = table.search(query_vector).limit(limit * 2).to_pandas()
        
        # Execute text search (if FTS index exists)
        # Note: LanceDB FTS support varies, this is a simplified version
        text_results = pd.DataFrame()  # Placeholder
        
        # Combine results (simplified)
        # In production, implement proper hybrid ranking
        results = vector_results.head(limit)
        
        # Apply additional filters if provided
        if filters and len(results) > 0:
            for key, value in filters.items():
                if key in results.columns:
                    results = results[results[key] == value]
        
        return results
    
    def get_clip_by_id(self, clip_id: str, user_id: str) -> Optional[Dict]:
        """Get clip by ID"""
        self._log_audit(user_id, "get", "clip", clip_id, {})
        
        table = self.lance_manager.get_table("clips")
        results = table.search().where(f"clip_id = '{clip_id}'").limit(1).to_pandas()
        
        if len(results) > 0:
            return results.iloc[0].to_dict()
        return None
    
    def get_frame_by_id(self, frame_id: str, user_id: str) -> Optional[Dict]:
        """Get frame by ID"""
        self._log_audit(user_id, "get", "frame", frame_id, {})
        
        table = self.lance_manager.get_table("frames")
        results = table.search().where(f"frame_id = '{frame_id}'").limit(1).to_pandas()
        
        if len(results) > 0:
            return results.iloc[0].to_dict()
        return None
    
    def get_sensor_frames_by_frame_id(self, frame_id: str, user_id: str) -> pd.DataFrame:
        """Get sensor frames by frame ID"""
        self._log_audit(user_id, "get", "sensor_frame", frame_id, {})
        
        table = self.lance_manager.get_table("sensor_frames")
        results = table.search().where(f"frame_id = '{frame_id}'").to_pandas()
        
        return results
    
    def hydrate_samples(
        self,
        sample_ids: List[str],
        sample_type: str,
        user_id: str
    ) -> pd.DataFrame:
        """
        Hydrate samples with full data
        
        Args:
            sample_ids: List of sample IDs
            sample_type: Type of samples (clip, frame, object)
            user_id: User ID
        
        Returns:
            DataFrame with hydrated samples
        """
        self._log_audit(user_id, "hydrate", sample_type, "", {"sample_count": len(sample_ids)})
        
        table_name = {
            "clip": "clips",
            "frame": "frames",
            "object": "object_annotations"
        }.get(sample_type, "clips")
        
        table = self.lance_manager.get_table(table_name)
        
        # Get all samples
        id_column = {
            "clip": "clip_id",
            "frame": "frame_id",
            "object": "annotation_id"
        }.get(sample_type, "clip_id")
        
        results = pd.DataFrame()
        for sample_id in sample_ids[:100]:  # Limit for demo
            sample_result = table.search().where(f"{id_column} = '{sample_id}'").limit(1).to_pandas()
            results = pd.concat([results, sample_result], ignore_index=True)
        
        return results
    
    def _log_audit(self, user_id: str, action: str, resource_type: str, resource_id: str, details: Dict):
        """Log audit trail"""
        log_id = str(uuid.uuid4())
        audit_log = AuditLog(
            log_id=log_id,
            user_id=user_id,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            details=details,
            ip_address="",  # Would be filled from request
            timestamp=datetime.utcnow()
        )
        self.db_session.add(audit_log)
        self.db_session.commit()
    
    def check_permission(self, user_id: str, resource_type: str, resource_id: str, action: str) -> bool:
        """Check user permission"""
        # Simplified permission check
        # In production, implement full ACL logic
        policy = self.db_session.query(PermissionPolicy).filter_by(
            user_id=user_id,
            resource_type=resource_type,
            resource_id=resource_id,
            action=action
        ).first()
        
        return policy is not None


def create_search_service(lance_db_uri: str = None, postgres_uri: str = None) -> SearchService:
    """Create search service instance"""
    lance_db_uri = lance_db_uri or LANCE_DB_URI
    postgres_uri = postgres_uri or POSTGRES_URI
    return SearchService(lance_db_uri, postgres_uri)