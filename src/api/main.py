"""
FastAPI Application - REST API for Auto Data Platform
"""
from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Optional, Any
import uvicorn

from ..config import *
from ..services import (
    create_ingestion_service,
    create_search_service,
    create_dataset_service,
    create_feature_service,
    create_case_service,
    create_ray_compute_service,
    create_kafka_event_service
)

# Create FastAPI app
app = FastAPI(
    title="Auto Data Platform API",
    description="Lance-first Autonomous Driving Multi-modal Data Platform",
    version="0.1.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request models
class SearchQuery(BaseModel):
    query: Dict[str, Any]
    user_id: str
    limit: int = 100
    offset: int = 0


class VectorSearchQuery(BaseModel):
    query_vector: List[float]
    table_name: str
    user_id: str
    limit: int = 100
    filters: Optional[Dict[str, Any]] = None


class DatasetCreateRequest(BaseModel):
    dataset_name: str
    task_type: str
    version: str
    source_query: Dict[str, Any]
    sampling_policy: Dict[str, Any]
    dedup_policy: Dict[str, Any]
    split_policy: Dict[str, Any]
    label_version: str
    feature_versions: List[str]
    created_by: str


class CaseCreateRequest(BaseModel):
    case_type: str
    case_subtype: str
    severity: str
    source_clip_id: str
    key_frame_id: str
    related_event_ids: Optional[List[str]] = None
    owner_team: str = ""


class EmbeddingRequest(BaseModel):
    frame_id: str
    image_uri: str
    model_name: str = "clip"
    model_version: str = "v1.0"


# Service dependencies
def get_ingestion_service():
    return create_ingestion_service()


def get_search_service():
    return create_search_service()


def get_dataset_service():
    return create_dataset_service()


def get_feature_service():
    return create_feature_service()


def get_case_service():
    return create_case_service()


# API endpoints

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Auto Data Platform API",
        "version": "0.1.0",
        "architecture": "Lance-first"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


# Data Source endpoints
@app.post("/data-sources")
async def create_data_source(
    source_type: str,
    source_name: str,
    source_uri: str,
    description: str = "",
    service: IngestionService = Depends(get_ingestion_service)
):
    """Create a new data source"""
    # Implementation would create data source in PostgreSQL
    return {"message": "Data source created", "source_type": source_type}


@app.get("/data-sources")
async def list_data_sources(
    service: IngestionService = Depends(get_ingestion_service)
):
    """List all data sources"""
    sources = service.list_data_sources()
    return {"data_sources": [s.source_id for s in sources]}


@app.post("/ingest/nuscenes-mini")
async def ingest_nuscenes_mini(
    dataset_path: str,
    service: IngestionService = Depends(get_ingestion_service)
):
    """Ingest nuScenes mini dataset"""
    source_id = service.ingest_nuscenes_mini(dataset_path)
    return {"message": "Dataset ingested", "source_id": source_id}


# Search endpoints
@app.post("/search/clips")
async def search_clips(
    query: SearchQuery,
    service: SearchService = Depends(get_search_service)
):
    """Search clips"""
    results = service.search_clips(query.query, query.user_id, query.limit, query.offset)
    return {"results": results.to_dict('records'), "count": len(results)}


@app.post("/search/frames")
async def search_frames(
    query: SearchQuery,
    service: SearchService = Depends(get_search_service)
):
    """Search frames"""
    results = service.search_frames(query.query, query.user_id, query.limit, query.offset)
    return {"results": results.to_dict('records'), "count": len(results)}


@app.post("/search/objects")
async def search_objects(
    query: SearchQuery,
    service: SearchService = Depends(get_search_service)
):
    """Search object annotations"""
    results = service.search_objects(query.query, query.user_id, query.limit, query.offset)
    return {"results": results.to_dict('records'), "count": len(results)}


@app.post("/search/vector")
async def vector_search(
    query: VectorSearchQuery,
    service: SearchService = Depends(get_search_service)
):
    """Vector similarity search"""
    results = service.vector_search(
        query.query_vector,
        query.table_name,
        query.user_id,
        query.limit,
        query.filters
    )
    return {"results": results.to_dict('records'), "count": len(results)}


@app.get("/clips/{clip_id}")
async def get_clip(
    clip_id: str,
    user_id: str,
    service: SearchService = Depends(get_search_service)
):
    """Get clip by ID"""
    clip = service.get_clip_by_id(clip_id, user_id)
    if clip:
        return clip
    raise HTTPException(status_code=404, detail="Clip not found")


@app.get("/frames/{frame_id}")
async def get_frame(
    frame_id: str,
    user_id: str,
    service: SearchService = Depends(get_search_service)
):
    """Get frame by ID"""
    frame = service.get_frame_by_id(frame_id, user_id)
    if frame:
        return frame
    raise HTTPException(status_code=404, detail="Frame not found")


# Dataset endpoints
@app.post("/datasets")
async def create_dataset(
    request: DatasetCreateRequest,
    service: DatasetService = Depends(get_dataset_service)
):
    """Create dataset version"""
    version_id = service.create_dataset_version(
        request.dataset_name,
        request.task_type,
        request.version,
        request.source_query,
        request.sampling_policy,
        request.dedup_policy,
        request.split_policy,
        request.label_version,
        request.feature_versions,
        request.created_by
    )
    return {"message": "Dataset version created", "version_id": version_id}


@app.get("/datasets/{version_id}")
async def get_dataset_version(
    version_id: str,
    service: DatasetService = Depends(get_dataset_service)
):
    """Get dataset version"""
    version = service.get_dataset_version(version_id)
    if version:
        return {
            "version_id": version.version_id,
            "dataset_name": version.dataset_name,
            "version": version.version,
            "status": version.status.value,
            "sample_count": version.sample_count
        }
    raise HTTPException(status_code=404, detail="Dataset version not found")


@app.get("/datasets")
async def list_datasets(
    dataset_name: Optional[str] = None,
    service: DatasetService = Depends(get_dataset_service)
):
    """List dataset versions"""
    versions = service.list_dataset_versions(dataset_name)
    return {
        "datasets": [
            {
                "version_id": v.version_id,
                "dataset_name": v.dataset_name,
                "version": v.version,
                "status": v.status.value
            }
            for v in versions
        ]
    }


@app.post("/datasets/{version_id}/approve")
async def approve_dataset(
    version_id: str,
    approver_id: str,
    service: DatasetService = Depends(get_dataset_service)
):
    """Approve dataset version"""
    success = service.approve_dataset_version(version_id, approver_id)
    if success:
        return {"message": "Dataset approved"}
    raise HTTPException(status_code=400, detail="Failed to approve dataset")


@app.get("/datasets/{version_id}/samples")
async def get_dataset_samples(
    version_id: str,
    split: Optional[str] = None,
    service: DatasetService = Depends(get_dataset_service)
):
    """Get dataset samples"""
    samples = service.get_dataset_samples(version_id, split)
    return {"samples": samples.to_dict('records'), "count": len(samples)}


# Feature endpoints
@app.post("/embeddings/frame")
async def generate_frame_embedding(
    request: EmbeddingRequest,
    service: FeatureService = Depends(get_feature_service)
):
    """Generate frame image embedding"""
    embedding_id = service.generate_frame_image_embeddings(
        request.frame_id,
        request.image_uri,
        request.model_name,
        request.model_version
    )
    return {"message": "Embedding generated", "embedding_id": embedding_id}


@app.post("/embeddings/batch")
async def batch_generate_embeddings(
    frame_ids: List[str],
    image_uris: List[str],
    model_name: str = "clip",
    model_version: str = "v1.0",
    service: FeatureService = Depends(get_feature_service)
):
    """Batch generate embeddings"""
    embedding_ids = service.batch_generate_embeddings(
        frame_ids,
        "frame",
        model_name,
        model_version
    )
    return {"message": "Batch embeddings generated", "count": len(embedding_ids)}


# Case endpoints
@app.post("/cases")
async def create_case(
    request: CaseCreateRequest,
    service: CaseService = Depends(get_case_service)
):
    """Create Corner Case"""
    case_id = service.create_case(
        request.case_type,
        request.case_subtype,
        request.severity,
        request.source_clip_id,
        request.key_frame_id,
        request.related_event_ids,
        request.owner_team
    )
    return {"message": "Case created", "case_id": case_id}


@app.get("/cases/{case_id}")
async def get_case(
    case_id: str,
    service: CaseService = Depends(get_case_service)
):
    """Get case by ID"""
    case = service.get_case(case_id)
    if case:
        return {
            "case_id": case.case_id,
            "case_type": case.case_type,
            "severity": case.severity,
            "status": case.status.value,
            "source_clip_id": case.source_clip_id
        }
    raise HTTPException(status_code=404, detail="Case not found")


@app.get("/cases")
async def list_cases(
    case_type: Optional[str] = None,
    severity: Optional[str] = None,
    service: CaseService = Depends(get_case_service)
):
    """List cases"""
    cases = service.list_cases(case_type, severity=severity)
    return {
        "cases": [
            {
                "case_id": c.case_id,
                "case_type": c.case_type,
                "severity": c.severity,
                "status": c.status.value
            }
            for c in cases
        ]
    }


@app.post("/cases/{case_id}/mine")
async def mine_similar_samples(
    case_id: str,
    similarity_threshold: float = 0.8,
    max_samples: int = 100,
    service: CaseService = Depends(get_case_service)
):
    """Mine similar samples for case"""
    candidate_ids = service.mine_similar_samples(case_id, similarity_threshold, max_samples)
    return {"message": "Similar samples mined", "candidate_count": len(candidate_ids)}


@app.post("/cases/{case_id}/add-to-dataset")
async def add_case_to_dataset(
    case_id: str,
    dataset_version_id: str,
    service: CaseService = Depends(get_case_service)
):
    """Add case to dataset"""
    success = service.add_candidates_to_dataset(case_id, dataset_version_id)
    if success:
        return {"message": "Case added to dataset"}
    raise HTTPException(status_code=400, detail="Failed to add case to dataset")


# Run server
def run_api_server(host: str = None, port: int = None):
    """Run API server"""
    host = host or API_HOST
    port = port or API_PORT
    uvicorn.run(app, host=host, port=port)