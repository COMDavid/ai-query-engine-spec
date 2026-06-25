"""
Lance Data Models and Schema Definitions
"""
import pyarrow as pa
from datetime import datetime
from typing import List, Optional


class LanceSchemas:
    """Schema definitions for all Lance tables"""
    
    @staticmethod
    def clips_schema() -> pa.Schema:
        """
        Schema for clips.lance
        Granularity: Driving clip
        """
        return pa.schema([
            ("clip_id", pa.string()),
            ("source_id", pa.string()),
            ("trip_id", pa.string()),
            ("vehicle_id", pa.string()),
            ("start_ts", pa.timestamp("ns")),
            ("end_ts", pa.timestamp("ns")),
            ("duration_ms", pa.int64()),
            ("city", pa.string()),
            ("road_type", pa.string()),
            ("weather", pa.string()),
            ("time_of_day", pa.string()),
            ("trigger_type", pa.string()),
            ("event_types", pa.list_(pa.string())),
            ("tags", pa.list_(pa.string())),
            ("raw_uri", pa.string()),
            ("preview_uri", pa.string()),
            ("thumbnail_uri", pa.string()),
            ("covered_h3_cells", pa.list_(pa.string())),
            ("covered_road_ids", pa.list_(pa.string())),
            ("covered_lane_ids", pa.list_(pa.string())),
            ("covered_intersection_ids", pa.list_(pa.string())),
            ("quality_score", pa.float32()),
            ("scene_value_score", pa.float32()),
            ("uniqueness_score", pa.float32()),
            ("metadata", pa.string()),  # JSON string
            ("created_at", pa.timestamp("ns")),
        ])
    
    @staticmethod
    def frames_schema() -> pa.Schema:
        """
        Schema for frames.lance
        Granularity: Key frame
        """
        return pa.schema([
            ("frame_id", pa.string()),
            ("clip_id", pa.string()),
            ("source_id", pa.string()),
            ("timestamp_ns", pa.int64()),
            ("frame_index", pa.int32()),
            ("ego_pose_x", pa.float32()),
            ("ego_pose_y", pa.float32()),
            ("ego_pose_z", pa.float32()),
            ("ego_pose_qw", pa.float32()),
            ("ego_pose_qx", pa.float32()),
            ("ego_pose_qy", pa.float32()),
            ("ego_pose_qz", pa.float32()),
            ("ego_pose_lat", pa.float64()),
            ("ego_pose_lon", pa.float64()),
            ("h3_cell", pa.string()),
            ("has_camera", pa.bool_()),
            ("has_lidar", pa.bool_()),
            ("has_radar", pa.bool_()),
            ("has_can", pa.bool_()),
            ("sensor_uris", pa.list_(pa.string())),
            ("object_count", pa.int32()),
            ("event_count", pa.int32()),
            ("tags", pa.list_(pa.string())),
            ("quality_score", pa.float32()),
        ])
    
    @staticmethod
    def sensor_frames_schema() -> pa.Schema:
        """
        Schema for sensor_frames.lance
        Granularity: Each frame's each sensor data
        """
        return pa.schema([
            ("sensor_frame_id", pa.string()),
            ("frame_id", pa.string()),
            ("clip_id", pa.string()),
            ("sensor_name", pa.string()),
            ("modality", pa.string()),
            ("timestamp_ns", pa.int64()),
            ("storage_uri", pa.string()),
            ("file_format", pa.string()),
            ("file_size_bytes", pa.int64()),
            ("checksum", pa.string()),
            ("width", pa.int32()),
            ("height", pa.int32()),
            ("encoding", pa.string()),
            ("calibration_id", pa.string()),
            ("quality_score", pa.float32()),
        ])
    
    @staticmethod
    def object_annotations_schema() -> pa.Schema:
        """
        Schema for object_annotations.lance
        Granularity: One object in one frame
        """
        return pa.schema([
            ("annotation_id", pa.string()),
            ("frame_id", pa.string()),
            ("clip_id", pa.string()),
            ("instance_id", pa.string()),
            ("label_version", pa.string()),
            ("taxonomy_version", pa.string()),
            ("category_name", pa.string()),
            ("canonical_category", pa.string()),
            ("box3d_center_x", pa.float32()),
            ("box3d_center_y", pa.float32()),
            ("box3d_center_z", pa.float32()),
            ("box3d_size_x", pa.float32()),
            ("box3d_size_y", pa.float32()),
            ("box3d_size_z", pa.float32()),
            ("box3d_quat_w", pa.float32()),
            ("box3d_quat_x", pa.float32()),
            ("box3d_quat_y", pa.float32()),
            ("box3d_quat_z", pa.float32()),
            ("box2d_x", pa.float32()),
            ("box2d_y", pa.float32()),
            ("box2d_width", pa.float32()),
            ("box2d_height", pa.float32()),
            ("coord_system", pa.string()),
            ("visibility_level", pa.string()),
            ("occlusion_level", pa.string()),
            ("distance_to_ego", pa.float32()),
            ("bearing_to_ego", pa.float32()),
            ("relative_position_x", pa.float32()),
            ("relative_position_y", pa.float32()),
            ("relative_position_z", pa.float32()),
            ("attributes", pa.string()),  # JSON string
            ("quality_score", pa.float32()),
            ("prev_annotation_id", pa.string()),
            ("next_annotation_id", pa.string()),
        ])
    
    @staticmethod
    def scene_events_schema() -> pa.Schema:
        """
        Schema for scene_events.lance
        Granularity: Event
        """
        return pa.schema([
            ("event_id", pa.string()),
            ("clip_id", pa.string()),
            ("key_frame_id", pa.string()),
            ("event_type", pa.string()),
            ("event_subtype", pa.string()),
            ("start_ts_ns", pa.int64()),
            ("end_ts_ns", pa.int64()),
            ("event_ts_ns", pa.int64()),
            ("severity", pa.string()),
            ("confidence", pa.float32()),
            ("trigger_source", pa.string()),
            ("trigger_version", pa.string()),
            ("related_object_ids", pa.list_(pa.string())),
            ("related_track_ids", pa.list_(pa.string())),
            ("related_eval_ids", pa.list_(pa.string())),
            ("status", pa.string()),
            ("metadata", pa.string()),  # JSON string
        ])
    
    @staticmethod
    def frame_image_embeddings_schema() -> pa.Schema:
        """
        Schema for frame_image_embeddings.lance
        Granularity: One frame image or sensor frame embedding
        """
        return pa.schema([
            ("embedding_id", pa.string()),
            ("target_type", pa.string()),
            ("target_id", pa.string()),
            ("frame_id", pa.string()),
            ("clip_id", pa.string()),
            ("sensor_name", pa.string()),
            ("timestamp_ns", pa.int64()),
            ("image_uri", pa.string()),
            ("thumbnail_uri", pa.string()),
            ("city", pa.string()),
            ("weather", pa.string()),
            ("time_of_day", pa.string()),
            ("road_type", pa.string()),
            ("tags", pa.list_(pa.string())),
            ("model_name", pa.string()),
            ("model_version", pa.string()),
            ("vector", pa.list_(pa.float32())),
            ("caption", pa.string()),
            ("objects_summary", pa.string()),
            ("quality_score", pa.float32()),
            ("scene_value_score", pa.float32()),
        ])
    
    @staticmethod
    def clip_video_embeddings_schema() -> pa.Schema:
        """
        Schema for clip_video_embeddings.lance
        Granularity: One clip's video-level embedding
        """
        return pa.schema([
            ("embedding_id", pa.string()),
            ("clip_id", pa.string()),
            ("start_ts_ns", pa.int64()),
            ("end_ts_ns", pa.int64()),
            ("video_preview_uri", pa.string()),
            ("key_frame_uris", pa.list_(pa.string())),
            ("model_name", pa.string()),
            ("model_version", pa.string()),
            ("vector", pa.list_(pa.float32())),
            ("scene_caption", pa.string()),
            ("tags", pa.list_(pa.string())),
            ("quality_score", pa.float32()),
            ("scene_value_score", pa.float32()),
        ])
    
    @staticmethod
    def trajectory_embeddings_schema() -> pa.Schema:
        """
        Schema for trajectory_embeddings.lance
        Granularity: Ego trajectory or object track
        """
        return pa.schema([
            ("trajectory_id", pa.string()),
            ("target_type", pa.string()),
            ("target_id", pa.string()),
            ("clip_id", pa.string()),
            ("category", pa.string()),
            ("start_ts_ns", pa.int64()),
            ("end_ts_ns", pa.int64()),
            ("trajectory_points_uri", pa.string()),
            ("trajectory_summary", pa.string()),
            ("behavior_tags", pa.list_(pa.string())),
            ("vector", pa.list_(pa.float32())),
        ])
    
    @staticmethod
    def dataset_samples_schema() -> pa.Schema:
        """
        Schema for dataset_samples.lance
        Granularity: One sample in training dataset
        """
        return pa.schema([
            ("dataset_version_id", pa.string()),
            ("dataset_name", pa.string()),
            ("task_type", pa.string()),
            ("split", pa.string()),
            ("sample_id", pa.string()),
            ("clip_id", pa.string()),
            ("frame_id", pa.string()),
            ("sensor_uris", pa.list_(pa.string())),
            ("label_uri", pa.string()),
            ("label_version", pa.string()),
            ("feature_versions", pa.list_(pa.string())),
            ("embedding_ids", pa.list_(pa.string())),
            ("case_ids", pa.list_(pa.string())),
            ("tags", pa.list_(pa.string())),
            ("quality_score", pa.float32()),
            ("sampling_weight", pa.float32()),
            ("created_at", pa.timestamp("ns")),
        ])
    
    @staticmethod
    def case_candidates_schema() -> pa.Schema:
        """
        Schema for case_candidates.lance
        Granularity: Case candidate sample
        """
        return pa.schema([
            ("candidate_id", pa.string()),
            ("case_id", pa.string()),
            ("clip_id", pa.string()),
            ("frame_id", pa.string()),
            ("similarity_score", pa.float32()),
            ("source_type", pa.string()),
            ("source_query", pa.string()),
            ("status", pa.string()),
            ("created_at", pa.timestamp("ns")),
        ])
    
    @staticmethod
    def case_similarity_edges_schema() -> pa.Schema:
        """
        Schema for case_similarity_edges.lance
        Granularity: Similarity edge between cases
        """
        return pa.schema([
            ("edge_id", pa.string()),
            ("case_id_1", pa.string()),
            ("case_id_2", pa.string()),
            ("similarity_score", pa.float32()),
            ("similarity_type", pa.string()),
            ("created_at", pa.timestamp("ns")),
        ])


class LanceTableManager:
    """Manager for Lance tables"""
    
    def __init__(self, db_uri: str):
        import lancedb
        self.db = lancedb.connect(db_uri)
        self.schemas = LanceSchemas()
    
    def create_table(self, table_name: str, schema: pa.Schema):
        """Create a Lance table with given schema"""
        if table_name not in self.db.table_names():
            # Create empty table with schema
            empty_table = pa.table({}, schema=schema)
            self.db.create_table(table_name, empty_table)
            print(f"Created table: {table_name}")
        else:
            print(f"Table already exists: {table_name}")
    
    def create_all_tables(self):
        """Create all Lance tables"""
        table_schemas = {
            "clips": self.schemas.clips_schema(),
            "frames": self.schemas.frames_schema(),
            "sensor_frames": self.schemas.sensor_frames_schema(),
            "object_annotations": self.schemas.object_annotations_schema(),
            "scene_events": self.schemas.scene_events_schema(),
            "frame_image_embeddings": self.schemas.frame_image_embeddings_schema(),
            "clip_video_embeddings": self.schemas.clip_video_embeddings_schema(),
            "trajectory_embeddings": self.schemas.trajectory_embeddings_schema(),
            "dataset_samples": self.schemas.dataset_samples_schema(),
            "case_candidates": self.schemas.case_candidates_schema(),
            "case_similarity_edges": self.schemas.case_similarity_edges_schema(),
        }
        
        for table_name, schema in table_schemas.items():
            self.create_table(table_name, schema)
    
    def get_table(self, table_name: str):
        """Get a Lance table"""
        return self.db.open_table(table_name)
    
    def insert_data(self, table_name: str, data: pa.Table):
        """Insert data into a Lance table"""
        table = self.get_table(table_name)
        table.add(data)
    
    def query_table(self, table_name: str, query: str = None, limit: int = 10):
        """Query a Lance table"""
        table = self.get_table(table_name)
        if query:
            return table.search(query).limit(limit).to_pandas()
        else:
            return table.to_pandas().head(limit)


def initialize_lance_database(db_uri: str):
    """Initialize Lance database with all tables"""
    manager = LanceTableManager(db_uri)
    manager.create_all_tables()
    return manager