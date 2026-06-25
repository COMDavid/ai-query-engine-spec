"""
Dataset Service - Training dataset construction
"""
import json
import uuid
from datetime import datetime
from typing import Dict, List, Optional, Any
import pandas as pd
import pyarrow as pa

from ..config import *
from ..models import (
    LanceTableManager, get_session, DatasetVersion, LabelVersion,
    OutboxEvent, DatasetStatus, ApprovalStatus
)
from .search_service import SearchService


class DatasetService:
    """Service for building and managing training datasets"""
    
    def __init__(self, lance_db_uri: str, postgres_uri: str):
        self.lance_manager = LanceTableManager(lance_db_uri)
        self.db_session = get_session(postgres_uri)
        self.search_service = SearchService(lance_db_uri, postgres_uri)
    
    def create_dataset_version(
        self,
        dataset_name: str,
        task_type: str,
        version: str,
        source_query: Dict[str, Any],
        sampling_policy: Dict[str, Any],
        dedup_policy: Dict[str, Any],
        split_policy: Dict[str, Any],
        label_version: str,
        feature_versions: List[str],
        created_by: str
    ) -> str:
        """
        Create a new dataset version
        
        Args:
            dataset_name: Dataset name
            task_type: Task type (perception, prediction, planning)
            version: Version string
            source_query: Query to select candidate samples
            sampling_policy: Sampling policy
            dedup_policy: Deduplication policy
            split_policy: Split policy (train/val/test)
            label_version: Label version ID
            feature_versions: List of feature version IDs
            created_by: Creator user ID
        
        Returns:
            dataset_version_id: ID of created dataset version
        """
        # Create dataset version record
        version_id = str(uuid.uuid4())
        dataset_version = DatasetVersion(
            version_id=version_id,
            dataset_name=dataset_name,
            task_type=task_type,
            version=version,
            label_version=label_version,
            feature_versions=json.dumps(feature_versions),
            status=DatasetStatus.BUILDING,
            approval_status=ApprovalStatus.PENDING,
            created_by=created_by,
            created_at=datetime.utcnow()
        )
        self.db_session.add(dataset_version)
        self.db_session.commit()
        
        # Build dataset samples
        try:
            self._build_dataset_samples(
                version_id,
                dataset_name,
                task_type,
                source_query,
                sampling_policy,
                dedup_policy,
                split_policy,
                label_version,
                feature_versions
            )
            
            # Update status
            dataset_version.status = DatasetStatus.VALIDATING
            self.db_session.commit()
            
            # Publish event
            self._publish_event("dataset_version_created", version_id, {
                "dataset_version_id": version_id,
                "dataset_name": dataset_name,
                "version": version,
                "created_by": created_by
            })
            
            return version_id
            
        except Exception as e:
            dataset_version.status = DatasetStatus.FAILED
            self.db_session.commit()
            raise
    
    def _build_dataset_samples(
        self,
        version_id: str,
        dataset_name: str,
        task_type: str,
        source_query: Dict[str, Any],
        sampling_policy: Dict[str, Any],
        dedup_policy: Dict[str, Any],
        split_policy: Dict[str, Any],
        label_version: str,
        feature_versions: List[str]
    ):
        """Build dataset samples"""
        # Get candidate samples
        candidate_samples = self._get_candidate_samples(source_query, task_type)
        
        # Apply quality filter
        quality_filtered = self._apply_quality_filter(candidate_samples, sampling_policy)
        
        # Apply deduplication
        deduplicated = self._apply_deduplication(quality_filtered, dedup_policy)
        
        # Apply distribution balancing
        balanced = self._apply_distribution_balancing(deduplicated, sampling_policy)
        
        # Apply sampling
        sampled = self._apply_sampling(balanced, sampling_policy)
        
        # Apply split
        split_samples = self._apply_split(sampled, split_policy)
        
        # Create dataset samples table
        samples_data = []
        for sample in split_samples:
            sample_id = str(uuid.uuid4())
            samples_data.append({
                "dataset_version_id": version_id,
                "dataset_name": dataset_name,
                "task_type": task_type,
                "split": sample.get("split", "train"),
                "sample_id": sample_id,
                "clip_id": sample.get("clip_id", ""),
                "frame_id": sample.get("frame_id", ""),
                "sensor_uris": sample.get("sensor_uris", []),
                "label_uri": "",
                "label_version": label_version,
                "feature_versions": feature_versions,
                "embedding_ids": [],
                "case_ids": [],
                "tags": sample.get("tags", []),
                "quality_score": sample.get("quality_score", 0.0),
                "sampling_weight": sample.get("sampling_weight", 1.0),
                "created_at": datetime.utcnow(),
            })
        
        # Insert into Lance
        if samples_data:
            samples_table = pa.table(samples_data, schema=self.lance_manager.schemas.dataset_samples_schema())
            self.lance_manager.insert_data("dataset_samples", samples_table)
            
            # Update dataset version with sample count
            dataset_version = self.db_session.query(DatasetVersion).filter_by(version_id=version_id).first()
            dataset_version.sample_count = len(samples_data)
            self.db_session.commit()
    
    def _get_candidate_samples(self, source_query: Dict[str, Any], task_type: str) -> List[Dict]:
        """Get candidate samples from query"""
        candidates = []
        
        # Search clips
        if "clip_query" in source_query:
            clips = self.search_service.search_clips(source_query["clip_query"], "system", limit=1000)
            for clip in clips.to_dict('records'):
                candidates.append({
                    "clip_id": clip["clip_id"],
                    "frame_id": "",
                    "quality_score": clip.get("quality_score", 0.0),
                    "tags": clip.get("tags", []),
                })
        
        # Search frames
        if "frame_query" in source_query:
            frames = self.search_service.search_frames(source_query["frame_query"], "system", limit=1000)
            for frame in frames.to_dict('records'):
                candidates.append({
                    "clip_id": frame["clip_id"],
                    "frame_id": frame["frame_id"],
                    "quality_score": frame.get("quality_score", 0.0),
                    "tags": frame.get("tags", []),
                })
        
        return candidates
    
    def _apply_quality_filter(self, samples: List[Dict], sampling_policy: Dict[str, Any]) -> List[Dict]:
        """Apply quality filter"""
        min_quality_score = sampling_policy.get("min_quality_score", 0.0)
        
        filtered = []
        for sample in samples:
            if sample.get("quality_score", 0.0) >= min_quality_score:
                filtered.append(sample)
        
        return filtered
    
    def _apply_deduplication(self, samples: List[Dict], dedup_policy: Dict[str, Any]) -> List[Dict]:
        """Apply deduplication"""
        dedup_type = dedup_policy.get("type", "clip")
        
        deduplicated = []
        seen_ids = set()
        
        for sample in samples:
            dedup_id = sample.get("clip_id") if dedup_type == "clip" else sample.get("frame_id")
            if dedup_id and dedup_id not in seen_ids:
                seen_ids.add(dedup_id)
                deduplicated.append(sample)
        
        return deduplicated
    
    def _apply_distribution_balancing(self, samples: List[Dict], sampling_policy: Dict[str, Any]) -> List[Dict]:
        """Apply distribution balancing"""
        # Simplified distribution balancing
        # In production, implement proper balancing based on metadata distributions
        return samples
    
    def _apply_sampling(self, samples: List[Dict], sampling_policy: Dict[str, Any]) -> List[Dict]:
        """Apply sampling"""
        max_samples = sampling_policy.get("max_samples", len(samples))
        
        # Simple random sampling
        # In production, implement stratified sampling
        return samples[:max_samples]
    
    def _apply_split(self, samples: List[Dict], split_policy: Dict[str, Any]) -> List[Dict]:
        """Apply train/val/test split"""
        train_ratio = split_policy.get("train_ratio", 0.8)
        val_ratio = split_policy.get("val_ratio", 0.1)
        test_ratio = split_policy.get("test_ratio", 0.1)
        
        total_samples = len(samples)
        train_count = int(total_samples * train_ratio)
        val_count = int(total_samples * val_ratio)
        
        split_samples = []
        for i, sample in enumerate(samples):
            if i < train_count:
                sample["split"] = "train"
            elif i < train_count + val_count:
                sample["split"] = "val"
            else:
                sample["split"] = "test"
            split_samples.append(sample)
        
        return split_samples
    
    def approve_dataset_version(self, version_id: str, approver_id: str) -> bool:
        """Approve dataset version for release"""
        dataset_version = self.db_session.query(DatasetVersion).filter_by(version_id=version_id).first()
        
        if dataset_version and dataset_version.status == DatasetStatus.VALIDATING:
            dataset_version.approval_status = ApprovalStatus.APPROVED
            dataset_version.status = DatasetStatus.RELEASED
            dataset_version.released_at = datetime.utcnow()
            self.db_session.commit()
            
            # Publish event
            self._publish_event("dataset_version_released", version_id, {
                "dataset_version_id": version_id,
                "approver_id": approver_id
            })
            
            return True
        
        return False
    
    def deprecate_dataset_version(self, version_id: str) -> bool:
        """Deprecate dataset version"""
        dataset_version = self.db_session.query(DatasetVersion).filter_by(version_id=version_id).first()
        
        if dataset_version and dataset_version.status == DatasetStatus.RELEASED:
            dataset_version.status = DatasetStatus.DEPRECATED
            dataset_version.deprecated_at = datetime.utcnow()
            self.db_session.commit()
            return True
        
        return False
    
    def get_dataset_version(self, version_id: str) -> Optional[DatasetVersion]:
        """Get dataset version by ID"""
        return self.db_session.query(DatasetVersion).filter_by(version_id=version_id).first()
    
    def list_dataset_versions(self, dataset_name: str = None) -> List[DatasetVersion]:
        """List dataset versions"""
        query = self.db_session.query(DatasetVersion)
        if dataset_name:
            query = query.filter_by(dataset_name=dataset_name)
        return query.all()
    
    def get_dataset_samples(self, version_id: str, split: str = None) -> pd.DataFrame:
        """Get dataset samples"""
        table = self.lance_manager.get_table("dataset_samples")
        
        filters = [f"dataset_version_id = '{version_id}'"]
        if split:
            filters.append(f"split = '{split}'")
        
        filter_str = " AND ".join(filters)
        results = table.search().where(filter_str).to_pandas()
        
        return results
    
    def _publish_event(self, event_type: str, aggregate_id: str, payload: Dict):
        """Publish event to outbox"""
        event_id = str(uuid.uuid4())
        outbox_event = OutboxEvent(
            event_id=event_id,
            event_type=event_type,
            aggregate_type="dataset_version",
            aggregate_id=aggregate_id,
            payload=payload,
            status="pending"
        )
        self.db_session.add(outbox_event)
        self.db_session.commit()


def create_dataset_service(lance_db_uri: str = None, postgres_uri: str = None) -> DatasetService:
    """Create dataset service instance"""
    lance_db_uri = lance_db_uri or LANCE_DB_URI
    postgres_uri = postgres_uri or POSTGRES_URI
    return DatasetService(lance_db_uri, postgres_uri)