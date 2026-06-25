"""
Case Service - Corner Case management and回流
"""
import uuid
from datetime import datetime
from typing import Dict, List, Optional
import pandas as pd
import pyarrow as pa

from ..config import *
from ..models import (
    LanceTableManager, get_session, CaseRecord, OutboxEvent,
    CaseStatus
)
from .search_service import SearchService


class CaseService:
    """Service for managing Corner Cases"""
    
    def __init__(self, lance_db_uri: str, postgres_uri: str):
        self.lance_manager = LanceTableManager(lance_db_uri)
        self.db_session = get_session(postgres_uri)
        self.search_service = SearchService(lance_db_uri, postgres_uri)
    
    def create_case(
        self,
        case_type: str,
        case_subtype: str,
        severity: str,
        source_clip_id: str,
        key_frame_id: str,
        related_event_ids: List[str] = None,
        owner_team: str = ""
    ) -> str:
        """
        Create a new Corner Case
        
        Args:
            case_type: Case type (perception_failure, planning_failure, etc.)
            case_subtype: Case subtype
            severity: Severity (critical, high, medium, low)
            source_clip_id: Source clip ID
            key_frame_id: Key frame ID
            related_event_ids: Related event IDs
            owner_team: Owner team
        
        Returns:
            case_id: ID of created case
        """
        # Create case record
        case_id = str(uuid.uuid4())
        case_record = CaseRecord(
            case_id=case_id,
            case_type=case_type,
            case_subtype=case_subtype,
            severity=severity,
            priority=0,
            status=CaseStatus.NEW,
            owner_team=owner_team,
            source_clip_id=source_clip_id,
            key_frame_id=key_frame_id,
            related_event_ids=related_event_ids or [],
            related_dataset_versions=[],
            first_seen_at=datetime.utcnow()
        )
        self.db_session.add(case_record)
        self.db_session.commit()
        
        # Publish event
        self._publish_event("case_created", case_id, {
            "case_id": case_id,
            "case_type": case_type,
            "severity": severity,
            "source_clip_id": source_clip_id
        })
        
        return case_id
    
    def mine_similar_samples(
        self,
        case_id: str,
        similarity_threshold: float = 0.8,
        max_samples: int = 100
    ) -> List[str]:
        """
        Mine similar samples for a case
        
        Args:
            case_id: Case ID
            similarity_threshold: Similarity threshold
            max_samples: Maximum samples to mine
        
        Returns:
            candidate_ids: List of candidate sample IDs
        """
        # Get case details
        case_record = self.db_session.query(CaseRecord).filter_by(case_id=case_id).first()
        
        if not case_record:
            raise ValueError(f"Case not found: {case_id}")
        
        # Get key frame embedding
        key_frame_id = case_record.key_frame_id
        
        # Search for similar embeddings
        embedding_table = self.lance_manager.get_table("frame_image_embeddings")
        key_embedding = embedding_table.search().where(f"frame_id = '{key_frame_id}'").limit(1).to_pandas()
        
        if len(key_embedding) == 0:
            # Generate mock embedding if not exists
            query_vector = list(np.random.randn(512))
        else:
            query_vector = key_embedding.iloc[0]["vector"]
        
        # Vector search for similar samples
        similar_embeddings = embedding_table.search(query_vector).limit(max_samples).to_pandas()
        
        # Create case candidates
        candidate_ids = []
        for similar in similar_embeddings.to_dict('records'):
            candidate_id = str(uuid.uuid4())
            
            candidate_data = {
                "candidate_id": candidate_id,
                "case_id": case_id,
                "clip_id": similar.get("clip_id", ""),
                "frame_id": similar.get("frame_id", ""),
                "similarity_score": similar.get("_distance", 0.0),
                "source_type": "vector_search",
                "source_query": "",
                "status": "pending",
                "created_at": datetime.utcnow(),
            }
            
            # Insert into Lance
            candidate_table = pa.table([candidate_data], schema=self.lance_manager.schemas.case_candidates_schema())
            self.lance_manager.insert_data("case_candidates", candidate_table)
            
            candidate_ids.append(candidate_id)
        
        # Update case status
        case_record.status = CaseStatus.DATA_MINED
        self.db_session.commit()
        
        return candidate_ids
    
    def add_candidates_to_dataset(
        self,
        case_id: str,
        dataset_version_id: str
    ) -> bool:
        """
        Add case candidates to dataset
        
        Args:
            case_id: Case ID
            dataset_version_id: Dataset version ID
        
        Returns:
            success: Whether operation succeeded
        """
        # Get case candidates
        candidates_table = self.lance_manager.get_table("case_candidates")
        candidates = candidates_table.search().where(f"case_id = '{case_id}'").to_pandas()
        
        if len(candidates) == 0:
            return False
        
        # Get dataset samples table
        dataset_samples_table = self.lance_manager.get_table("dataset_samples")
        
        # Add candidates to dataset
        for candidate in candidates.to_dict('records'):
            sample_id = str(uuid.uuid4())
            
            sample_data = {
                "dataset_version_id": dataset_version_id,
                "dataset_name": "",
                "task_type": "",
                "split": "train",
                "sample_id": sample_id,
                "clip_id": candidate.get("clip_id", ""),
                "frame_id": candidate.get("frame_id", ""),
                "sensor_uris": [],
                "label_uri": "",
                "label_version": "",
                "feature_versions": [],
                "embedding_ids": [],
                "case_ids": [case_id],
                "tags": [],
                "quality_score": 0.0,
                "sampling_weight": 1.0,
                "created_at": datetime.utcnow(),
            }
            
            # Insert into dataset samples
            sample_table = pa.table([sample_data], schema=self.lance_manager.schemas.dataset_samples_schema())
            self.lance_manager.insert_data("dataset_samples", sample_table)
        
        # Update case status
        case_record = self.db_session.query(CaseRecord).filter_by(case_id=case_id).first()
        case_record.status = CaseStatus.ADDED_TO_DATASET
        case_record.related_dataset_versions = [dataset_version_id]
        self.db_session.commit()
        
        return True
    
    def resolve_case(
        self,
        case_id: str,
        resolution_notes: str
    ) -> bool:
        """
        Resolve a case
        
        Args:
            case_id: Case ID
            resolution_notes: Resolution notes
        
        Returns:
            success: Whether operation succeeded
        """
        case_record = self.db_session.query(CaseRecord).filter_by(case_id=case_id).first()
        
        if case_record:
            case_record.status = CaseStatus.RESOLVED
            case_record.resolution_notes = resolution_notes
            case_record.resolved_at = datetime.utcnow()
            self.db_session.commit()
            return True
        
        return False
    
    def get_case(self, case_id: str) -> Optional[CaseRecord]:
        """Get case by ID"""
        return self.db_session.query(CaseRecord).filter_by(case_id=case_id).first()
    
    def list_cases(
        self,
        case_type: str = None,
        status: CaseStatus = None,
        severity: str = None
    ) -> List[CaseRecord]:
        """List cases"""
        query = self.db_session.query(CaseRecord)
        
        if case_type:
            query = query.filter_by(case_type=case_type)
        if status:
            query = query.filter_by(status=status)
        if severity:
            query = query.filter_by(severity=severity)
        
        return query.all()
    
    def get_case_candidates(self, case_id: str) -> pd.DataFrame:
        """Get case candidates"""
        candidates_table = self.lance_manager.get_table("case_candidates")
        candidates = candidates_table.search().where(f"case_id = '{case_id}'").to_pandas()
        
        return candidates
    
    def _publish_event(self, event_type: str, aggregate_id: str, payload: Dict):
        """Publish event to outbox"""
        event_id = str(uuid.uuid4())
        outbox_event = OutboxEvent(
            event_id=event_id,
            event_type=event_type,
            aggregate_type="case",
            aggregate_id=aggregate_id,
            payload=payload,
            status="pending"
        )
        self.db_session.add(outbox_event)
        self.db_session.commit()


def create_case_service(lance_db_uri: str = None, postgres_uri: str = None) -> CaseService:
    """Create case service instance"""
    lance_db_uri = lance_db_uri or LANCE_DB_URI
    postgres_uri = postgres_uri or POSTGRES_URI
    return CaseService(lance_db_uri, postgres_uri)