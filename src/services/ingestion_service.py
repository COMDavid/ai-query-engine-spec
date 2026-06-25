"""
Ingestion Service - Data ingestion and normalization
"""
import os
import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
import pyarrow as pa

from ..config import *
from ..models import LanceTableManager, get_session, IngestTask, DataSource, OutboxEvent


class IngestionService:
    """Service for ingesting and normalizing data"""
    
    def __init__(self, lance_db_uri: str, postgres_uri: str):
        self.lance_manager = LanceTableManager(lance_db_uri)
        self.db_session = get_session(postgres_uri)
    
    def ingest_nuscenes_mini(self, dataset_path: str) -> str:
        """
        Ingest nuScenes mini dataset
        
        Args:
            dataset_path: Path to nuScenes mini dataset
        
        Returns:
            source_id: ID of the created data source
        """
        # Create data source
        source_id = str(uuid.uuid4())
        data_source = DataSource(
            source_id=source_id,
            source_type="public_dataset",
            source_name="nuScenes Mini v1",
            source_uri=dataset_path,
            description="Mini dataset from nuScenes for testing",
            config={"format": "nuscenes", "version": "v1.0-mini"},
            status="active"
        )
        self.db_session.add(data_source)
        self.db_session.commit()
        
        # Load dataset info
        dataset_info_path = Path(dataset_path) / "datasets" / "nuscenes_mini_v1" / "dataset_info.json"
        if dataset_info_path.exists():
            with open(dataset_info_path) as f:
                dataset_info = json.load(f)
        
        # Load metadata
        clips_path = Path(dataset_path) / "metadata" / "clips.json"
        if clips_path.exists():
            with open(clips_path) as f:
                clips_metadata = json.load(f)
        
        # Process clips
        for clip_meta in clips_metadata:
            self._process_clip(clip_meta, source_id, dataset_path)
        
        # Publish event
        self._publish_event("raw_clip_uploaded", source_id, {
            "source_id": source_id,
            "clip_count": len(clips_metadata),
            "dataset_name": "nuScenes Mini v1"
        })
        
        return source_id
    
    def _process_clip(self, clip_meta: Dict, source_id: str, dataset_path: str):
        """Process a single clip"""
        clip_id = clip_meta.get("clip_id", str(uuid.uuid4()))
        
        # Create ingest task
        task_id = str(uuid.uuid4())
        ingest_task = IngestTask(
            task_id=task_id,
            source_id=source_id,
            clip_id=clip_id,
            task_type="clip_normalization",
            status="running",
            started_at=datetime.utcnow()
        )
        self.db_session.add(ingest_task)
        self.db_session.commit()
        
        try:
            # Normalize clip data to Lance format
            clip_data = self._normalize_clip_data(clip_meta, clip_id, source_id)
            
            # Insert into Lance
            clip_table = pa.table([clip_data], schema=self.lance_manager.schemas.clips_schema())
            self.lance_manager.insert_data("clips", clip_table)
            
            # Process frames
            frames_data = self._process_frames_for_clip(clip_id, source_id, dataset_path, clip_meta)
            if frames_data:
                frames_table = pa.table(frames_data, schema=self.lance_manager.schemas.frames_schema())
                self.lance_manager.insert_data("frames", frames_table)
            
            # Process sensor frames
            sensor_frames_data = self._process_sensor_frames_for_clip(clip_id, source_id, dataset_path, clip_meta)
            if sensor_frames_data:
                sensor_frames_table = pa.table(sensor_frames_data, schema=self.lance_manager.schemas.sensor_frames_schema())
                self.lance_manager.insert_data("sensor_frames", sensor_frames_table)
            
            # Update task status
            ingest_task.status = "completed"
            ingest_task.completed_at = datetime.utcnow()
            ingest_task.progress = 100.0
            self.db_session.commit()
            
            # Publish event
            self._publish_event("clip_normalized", clip_id, {
                "clip_id": clip_id,
                "source_id": source_id,
                "frame_count": len(frames_data) if frames_data else 0
            })
            
        except Exception as e:
            ingest_task.status = "failed"
            ingest_task.error_message = str(e)
            self.db_session.commit()
            raise
    
    def _normalize_clip_data(self, clip_meta: Dict, clip_id: str, source_id: str) -> Dict:
        """Normalize clip metadata to Lance format"""
        start_time = datetime.fromisoformat(clip_meta.get("start_time", "2018-08-01 15:16:36.040000"))
        end_time = datetime.fromisoformat(clip_meta.get("end_time", "2018-08-30 15:16:55.040000"))
        
        return {
            "clip_id": clip_id,
            "source_id": source_id,
            "trip_id": clip_meta.get("trip_id", ""),
            "vehicle_id": clip_meta.get("vehicle_id", ""),
            "start_ts": start_time,
            "end_ts": end_time,
            "duration_ms": clip_meta.get("duration", 0),
            "city": clip_meta.get("city", "unknown"),
            "road_type": clip_meta.get("road_type", "urban"),
            "weather": clip_meta.get("weather", "clear"),
            "time_of_day": "day",  # Default
            "trigger_type": "manual",
            "event_types": clip_meta.get("event_type", []) if clip_meta.get("event_type") else [],
            "tags": clip_meta.get("scene_tags", []),
            "raw_uri": clip_meta.get("raw_uri", ""),
            "preview_uri": "",
            "thumbnail_uri": "",
            "covered_h3_cells": [],
            "covered_road_ids": [],
            "covered_lane_ids": [],
            "covered_intersection_ids": [],
            "quality_score": clip_meta.get("quality_score", 0.0),
            "scene_value_score": 0.0,
            "uniqueness_score": 0.0,
            "metadata": json.dumps(clip_meta),
            "created_at": datetime.utcnow(),
        }
    
    def _process_frames_for_clip(self, clip_id: str, source_id: str, dataset_path: str, clip_meta: Dict) -> List[Dict]:
        """Process frames for a clip"""
        frames_path = Path(dataset_path) / "metadata" / "frames.json"
        if not frames_path.exists():
            return []
        
        # Read frames metadata (only first 1000 lines due to size)
        frames_data = []
        with open(frames_path) as f:
            for i, line in enumerate(f):
                if i >= 1000:  # Limit for demo
                    break
                try:
                    frame_meta = json.loads(line)
                    if frame_meta.get("clip_id") == clip_id:
                        frames_data.append(self._normalize_frame_data(frame_meta, clip_id, source_id))
                except:
                    continue
        
        return frames_data
    
    def _normalize_frame_data(self, frame_meta: Dict, clip_id: str, source_id: str) -> Dict:
        """Normalize frame metadata to Lance format"""
        return {
            "frame_id": frame_meta.get("frame_id", str(uuid.uuid4())),
            "clip_id": clip_id,
            "source_id": source_id,
            "timestamp_ns": frame_meta.get("timestamp_ns", 0),
            "frame_index": frame_meta.get("frame_index", 0),
            "ego_pose_x": frame_meta.get("ego_pose", {}).get("x", 0.0),
            "ego_pose_y": frame_meta.get("ego_pose", {}).get("y", 0.0),
            "ego_pose_z": frame_meta.get("ego_pose", {}).get("z", 0.0),
            "ego_pose_qw": frame_meta.get("ego_pose", {}).get("qw", 1.0),
            "ego_pose_qx": frame_meta.get("ego_pose", {}).get("qx", 0.0),
            "ego_pose_qy": frame_meta.get("ego_pose", {}).get("qy", 0.0),
            "ego_pose_qz": frame_meta.get("ego_pose", {}).get("qz", 0.0),
            "ego_pose_lat": frame_meta.get("ego_pose", {}).get("lat", 0.0),
            "ego_pose_lon": frame_meta.get("ego_pose", {}).get("lon", 0.0),
            "h3_cell": "",
            "has_camera": True,
            "has_lidar": False,
            "has_radar": False,
            "has_can": False,
            "sensor_uris": [],
            "object_count": 0,
            "event_count": 0,
            "tags": [],
            "quality_score": 0.0,
        }
    
    def _process_sensor_frames_for_clip(self, clip_id: str, source_id: str, dataset_path: str, clip_meta: Dict) -> List[Dict]:
        """Process sensor frames for a clip"""
        # For demo, create sample sensor frames
        sensor_frames_data = []
        
        # Get raw data directory
        raw_dir = Path(dataset_path) / "raw" / "n008" / "CAM_BACK"
        if raw_dir.exists():
            # Get first 10 images for demo
            image_files = sorted(raw_dir.glob("*.jpg"))[:10]
            
            for i, image_file in enumerate(image_files):
                sensor_frame_id = str(uuid.uuid4())
                sensor_frames_data.append({
                    "sensor_frame_id": sensor_frame_id,
                    "frame_id": str(uuid.uuid4()),
                    "clip_id": clip_id,
                    "sensor_name": "CAM_BACK",
                    "modality": "camera",
                    "timestamp_ns": int(image_file.stem.split("__")[-1]),
                    "storage_uri": str(image_file),
                    "file_format": "jpg",
                    "file_size_bytes": image_file.stat().st_size,
                    "checksum": "",
                    "width": 1600,
                    "height": 900,
                    "encoding": "jpg",
                    "calibration_id": "",
                    "quality_score": 0.0,
                })
        
        return sensor_frames_data
    
    def _publish_event(self, event_type: str, aggregate_id: str, payload: Dict):
        """Publish event to outbox"""
        event_id = str(uuid.uuid4())
        outbox_event = OutboxEvent(
            event_id=event_id,
            event_type=event_type,
            aggregate_type="clip",
            aggregate_id=aggregate_id,
            payload=payload,
            status="pending"
        )
        self.db_session.add(outbox_event)
        self.db_session.commit()
    
    def get_ingest_task_status(self, task_id: str) -> Optional[IngestTask]:
        """Get ingest task status"""
        return self.db_session.query(IngestTask).filter_by(task_id=task_id).first()
    
    def list_data_sources(self) -> List[DataSource]:
        """List all data sources"""
        return self.db_session.query(DataSource).all()


def create_ingestion_service(lance_db_uri: str = None, postgres_uri: str = None) -> IngestionService:
    """Create ingestion service instance"""
    lance_db_uri = lance_db_uri or LANCE_DB_URI
    postgres_uri = postgres_uri or POSTGRES_URI
    return IngestionService(lance_db_uri, postgres_uri)