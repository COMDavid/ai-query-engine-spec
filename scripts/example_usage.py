"""
Example usage of Auto Data Platform
"""
import sys
sys.path.append('..')

from src.config import *
from src.services import (
    create_ingestion_service,
    create_search_service,
    create_dataset_service,
    create_feature_service,
    create_case_service
)


def example_workflow():
    """Example workflow demonstrating platform capabilities"""
    
    print("=== Auto Data Platform Example Workflow ===\n")
    
    # 1. Initialize platform
    print("1. Initializing platform...")
    from scripts.initialize import initialize_platform
    lance_manager, db_session = initialize_platform()
    
    # 2. Ingest nuScenes mini dataset
    print("\n2. Ingesting nuScenes mini dataset...")
    ingestion_service = create_ingestion_service()
    dataset_path = str(DATA_DIR)
    source_id = ingestion_service.ingest_nuscenes_mini(dataset_path)
    print(f"Dataset ingested with source_id: {source_id}")
    
    # 3. Search clips
    print("\n3. Searching clips...")
    search_service = create_search_service()
    clips = search_service.search_clips(
        {"city": "unknown", "weather": "clear"},
        "user_001",
        limit=10
    )
    print(f"Found {len(clips)} clips")
    
    if len(clips) > 0:
        clip_id = clips.iloc[0]['clip_id']
        print(f"First clip ID: {clip_id}")
        
        # 4. Get clip details
        print("\n4. Getting clip details...")
        clip_details = search_service.get_clip_by_id(clip_id, "user_001")
        print(f"Clip details: {clip_details.get('city', 'N/A')}, {clip_details.get('weather', 'N/A')}")
        
        # 5. Search frames for clip
        print("\n5. Searching frames for clip...")
        frames = search_service.search_frames(
            {"clip_id": clip_id},
            "user_001",
            limit=10
        )
        print(f"Found {len(frames)} frames")
        
        if len(frames) > 0:
            frame_id = frames.iloc[0]['frame_id']
            print(f"First frame ID: {frame_id}")
            
            # 6. Generate embedding for frame
            print("\n6. Generating embedding for frame...")
            feature_service = create_feature_service()
            embedding_id = feature_service.generate_frame_image_embeddings(
                frame_id,
                "",
                model_name="clip",
                model_version="v1.0"
            )
            print(f"Generated embedding: {embedding_id}")
            
            # 7. Create dataset version
            print("\n7. Creating dataset version...")
            dataset_service = create_dataset_service()
            version_id = dataset_service.create_dataset_version(
                dataset_name="perception_train",
                task_type="perception",
                version="v1.0",
                source_query={"clip_query": {"city": "unknown"}},
                sampling_policy={"min_quality_score": 0.0, "max_samples": 100},
                dedup_policy={"type": "clip"},
                split_policy={"train_ratio": 0.8, "val_ratio": 0.1, "test_ratio": 0.1},
                label_version="v1.0",
                feature_versions=["v1.0"],
                created_by="user_001"
            )
            print(f"Created dataset version: {version_id}")
            
            # 8. Get dataset samples
            print("\n8. Getting dataset samples...")
            samples = dataset_service.get_dataset_samples(version_id, split="train")
            print(f"Found {len(samples)} training samples")
            
            # 9. Create Corner Case
            print("\n9. Creating Corner Case...")
            case_service = create_case_service()
            case_id = case_service.create_case(
                case_type="perception_failure",
                case_subtype="object_missed",
                severity="high",
                source_clip_id=clip_id,
                key_frame_id=frame_id,
                owner_team="perception_team"
            )
            print(f"Created case: {case_id}")
            
            # 10. Mine similar samples for case
            print("\n10. Mining similar samples for case...")
            candidate_ids = case_service.mine_similar_samples(case_id, max_samples=10)
            print(f"Mined {len(candidate_ids)} similar samples")
            
            print("\n=== Workflow Complete ===")
            print(f"Created:")
            print(f"  - 1 data source")
            print(f"  - {len(clips)} clips")
            print(f"  - {len(frames)} frames")
            print(f"  - 1 embedding")
            print(f"  - 1 dataset version with {len(samples)} samples")
            print(f"  - 1 corner case with {len(candidate_ids)} candidates")


if __name__ == "__main__":
    example_workflow()